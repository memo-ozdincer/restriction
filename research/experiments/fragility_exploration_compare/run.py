#!/usr/bin/env python3
"""Selected exact learned full-adder checkpoint, matched noise continuations."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import base

MODES=('rare','rare-shuffle','temp','entropy')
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

def exploration_batch(w,x,y,groups,mode,arng,nrng,stream,update):
    """Native exact verifier; four explicit selection/exploration objectives."""
    B0=len(x);x=np.repeat(x,groups,axis=0);y=np.repeat(y,groups,axis=0)
    B,N,_=x.shape;C=len(w['sum'])
    eps=nrng.standard_normal((6,B,N,C),dtype=np.float32)
    lnoise=nrng.standard_normal((B,N),dtype=np.float32) # consume historical stream
    _,cl,_=base.forward(w,x,6);_,pl,_=base.forward(w,x,6,.3*eps)
    dif=pl-cl;sd1=float(np.sqrt(np.mean(dif[:,:-1]**2)));sd2=float(np.sqrt(np.mean(dif[:,-1]**2)))
    p,logits,ca=base.forward(w,x,6,cache=True)
    if mode=='temp':p=base.sigmoid(logits/2.)
    acts=(arng.random(p.shape)<p).astype(np.int64)
    wins=np.all(acts==y,axis=1)
    assert np.array_equal(wins,[base.verify(a,b) for a,b in zip(x,acts)])
    scores=wins.reshape(B0,groups).astype('f');adv=scores-scores.mean(1,keepdims=True)
    mixed=(scores.sum(1)>0)&(scores.sum(1)<groups)
    logq=np.log(np.clip(np.where(acts,p,1-p).astype(np.float64),1e-30,1.)).sum(1)
    weights=np.ones(B0,dtype='f')
    if mode in ('rare','rare-shuffle') and mixed.any():
        raw=np.minimum(10.,np.exp(-.5*np.maximum(logq,np.log(.01)))).reshape(B0,groups)
        weights[mixed]=((raw*scores).sum(1)[mixed]/scores.sum(1)[mixed]).astype('f')
        weights[mixed]/=weights[mixed].mean()
        if mode=='rare-shuffle':
            srng=np.random.default_rng(np.random.SeedSequence([43,stream,update,653]))
            weights[mixed]=srng.permutation(weights[mixed])
        adv*=weights[:,None]
    dl=(p-acts.astype('f'))*adv.reshape(-1,1)/B
    if mode=='temp':dl*=.5
    if mode=='entropy':dl+=.02*p*(1-p)*logits/(B*N)
    g=base.backward(w,ca,dl)
    entropy=-np.mean(p.astype(np.float64)*np.log(np.clip(p,1e-30,1))+(1-p).astype(np.float64)*np.log(np.clip(1-p,1e-30,1)))
    return g,{'attempts':B,'wins':int(wins.sum()),'mixed':int(mixed.sum()),
              'forward_ticks':18*B,'backward_ticks':6*B,'sum_noise_rms':sd1,'carry_noise_rms':sd2,
              'entropy':float(entropy),'success_surprisal_sum':float(-logq[wins].sum()),
              'weight_min':float(weights.min()),'weight_max':float(weights.max()),
              'weight_mean':float(weights[mixed].mean()) if mixed.any() else 1.}

def train(a):
    t0=time.monotonic();w,m,v,info=load(a.checkpoint,a.meta)
    cfg=info['source_config'];start=info['training_update'];rng=streams(info,a.stream);trng,arng,nrng=rng
    initial=base.hash_state(w,m,v);rng_ih=rng_hash(rng);before=evaluate(w,a.eval_n)
    counts={k:0 for k in ('attempts','wins','mixed','forward_ticks','backward_ticks','forward_node_ticks','backward_node_ticks','success_surprisal_sum')}
    widths={str(j):0 for j in range(1,6)};hist=[];task_hash=hashlib.sha256()
    for j in range(start+1,a.updates+1):
        width=int(trng.integers(1,6));widths[str(width)]+=1;x,y=base.tasks(trng,cfg['batch'],width,'random')
        task_hash.update(x.tobytes());task_hash.update(y.tobytes())
        g,s=exploration_batch(w,x,y,cfg['groups'],a.mode,arng,nrng,a.stream,j);gn=base.update(w,m,v,g,j,cfg['lr'])
        s['forward_node_ticks']=s['forward_ticks']*(width+1);s['backward_node_ticks']=s['backward_ticks']*(width+1)
        for k in counts:counts[k]+=s[k]
        if j%200==0 or j==a.updates:
            hist.append(dict(update=j,native=base.evaluate(w,5,'random',[6],a.eval_n,97005)['6'],grad_norm=gn,counts=dict(counts),
                             sum_noise_rms=s['sum_noise_rms'],carry_noise_rms=s['carry_noise_rms'],entropy=s['entropy'],weight_min=s['weight_min'],weight_max=s['weight_max'],weight_mean=s['weight_mean']))
    ev=evaluate(w,a.eval_n)
    out=dict(config=vars(a),initial_hash=initial,initial_rng_hash=rng_ih,final_rng_hash=rng_hash(rng),task_stream_hash=task_hash.hexdigest(),
             source_checkpoint_sha256=info['checkpoint_sha256'],before=before,history=hist,counts=counts,widths=widths,
             eval=ev,weights={k:z.tolist() for k,z in w.items()},
             optimizer={'step':a.updates,'m':{k:z.tolist() for k,z in m.items()},'v':{k:z.tolist() for k,z in v.items()}},
             final_rng_states=[r.bit_generator.state for r in rng],final_state_hash=base.hash_state(w,m,v),seconds=time.monotonic()-t0)
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2)+'\n')
    print(a.mode,a.stream,round(out['seconds'],1),{f'{w}-random/{t}':round(ev[f'{w}-random'][str(t)]['exact'],4) for w,t in [(5,6),(8,12),(16,32),(32,64)]},flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--stream',choices=STREAMS,type=int,required=True)
    p.add_argument('--out',required=True);p.add_argument('--checkpoint',default=str(ROOT/'checkpoint.npz'));p.add_argument('--meta',default=str(ROOT/'checkpoint.json'))
    p.add_argument('--updates',type=int,default=4000);p.add_argument('--eval-n',type=int,default=512)
    a=p.parse_args();assert a.updates>2400;train(a)
if __name__=='__main__':main()
