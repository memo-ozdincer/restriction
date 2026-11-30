#!/usr/bin/env python3
"""Selected exact learned full-adder checkpoint, matched noise continuations."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import base

MODES=base.MODES
STREAMS=(0,1,2)
ROOT=Path(__file__).resolve().parent

def load(checkpoint,meta):
    cp=Path(checkpoint);info=json.loads(Path(meta).read_text())
    assert hashlib.sha256(cp.read_bytes()).hexdigest()==info['checkpoint_sha256']
    with np.load(cp) as z:
        ds=[{k:z[f'{name}_{k}'].copy() for k in info['keys']} for name in ('w','m','v')]
    assert base.hash_state(*ds)==info['source_fork_hash']
    return (*ds,info)

def streams(info,stream):
    if stream==0:
        rng=[np.random.default_rng() for _ in range(3)]
        for r,s in zip(rng,info['rng_states']):r.bit_generator.state=s
        return rng
    return [np.random.default_rng(np.random.SeedSequence([43,stream,role,20261130])) for role in range(3)]

def rng_hash(rng):return hashlib.sha256(json.dumps([r.bit_generator.state for r in rng],sort_keys=True).encode()).hexdigest()

def evaluate(w,n):
    ev={}
    for width in (5,8,16,32):
        for kind in ('random','balanced','propagate'):
            ev[f'{width}-{kind}']=base.evaluate(w,width,kind,[6,12,18,24,32,48,64],n,97000+width+1000*('random','balanced','propagate').index(kind))
    return ev

def train(a):
    t0=time.monotonic();w,m,v,info=load(a.checkpoint,a.meta)
    cfg=info['source_config'];start=info['training_update'];rng=streams(info,a.stream);trng,arng,nrng=rng
    initial=base.hash_state(w,m,v);rng_ih=rng_hash(rng);before=evaluate(w,a.eval_n)
    counts={k:0 for k in ('attempts','wins','mixed','forward_ticks','backward_ticks','forward_node_ticks','backward_node_ticks')}
    widths={str(j):0 for j in range(1,6)};hist=[];task_hash=hashlib.sha256()
    for j in range(start+1,a.updates+1):
        width=int(trng.integers(1,6));widths[str(width)]+=1;x,y=base.tasks(trng,cfg['batch'],width,'random')
        task_hash.update(x.tobytes());task_hash.update(y.tobytes())
        g,s=base.batch(w,x,y,cfg['groups'],a.mode,arng,nrng);gn=base.update(w,m,v,g,j,cfg['lr'])
        s['forward_node_ticks']=s['forward_ticks']*(width+1);s['backward_node_ticks']=s['backward_ticks']*(width+1)
        for k in counts:counts[k]+=s[k]
        if j%200==0 or j==a.updates:
            hist.append(dict(update=j,native=base.evaluate(w,5,'random',[6],a.eval_n,97005)['6'],grad_norm=gn,counts=dict(counts),
                             sum_noise_rms=s['sum_noise_rms'],carry_noise_rms=s['carry_noise_rms']))
    ev=evaluate(w,a.eval_n)
    out=dict(config=vars(a),initial_hash=initial,initial_rng_hash=rng_ih,final_rng_hash=rng_hash(rng),task_stream_hash=task_hash.hexdigest(),
             source_checkpoint_sha256=info['checkpoint_sha256'],before=before,history=hist,counts=counts,widths=widths,
             eval=ev,weights={k:z.tolist() for k,z in w.items()},seconds=time.monotonic()-t0)
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2)+'\n')
    print(a.mode,a.stream,round(out['seconds'],1),{f'{w}-random/{t}':round(ev[f'{w}-random'][str(t)]['exact'],4) for w,t in [(5,6),(8,12),(16,32),(32,64)]},flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--stream',choices=STREAMS,type=int,required=True)
    p.add_argument('--out',required=True);p.add_argument('--checkpoint',default=str(ROOT/'checkpoint.npz'));p.add_argument('--meta',default=str(ROOT/'checkpoint.json'))
    p.add_argument('--updates',type=int,default=4000);p.add_argument('--eval-n',type=int,default=512)
    a=p.parse_args();assert a.updates>2400;train(a)
if __name__=='__main__':main()
