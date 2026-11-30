#!/usr/bin/env python3
"""Readout transplant and terminal-only native speed specialization."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import base
ROOT=Path(__file__).resolve().parent
MODES=('frozen','full','head','random')
CORE=('self','near','obs','bias')
HEAD=('sum','sum_b','carry','carry_b')
STREAMS=(0,1,2)

def convert(z):return {k:np.array(v,'f') for k,v in z.items()}
def arrays(z):return {k:a.tolist() for k,a in z.items()}
def digest(z):return hashlib.sha256(b''.join(a.tobytes() for a in z.values())).hexdigest()
def rng_hash(rr):return hashlib.sha256(json.dumps([r.bit_generator.state for r in rr],sort_keys=True).encode()).hexdigest()
def donors(stream,path=ROOT/'donors.json'):
    d=json.loads(Path(path).read_text())[stream];assert d['stream']==stream
    n=convert(d['noise30']['weights']);f=convert(d['fixed']['weights'])
    assert tuple(n)==tuple(f)==CORE+HEAD
    return n,f,d

def hybrid(n,f):return {k:(n if k in CORE else f)[k].copy() for k in n}
def make_mask(w,mode,stream):
    masks={k:np.full(a.shape,mode=='full' or (mode=='head' and k in HEAD),dtype=bool) for k,a in w.items()}
    n=sum(w[k].size for k in HEAD)
    if mode=='random':
        rng=np.random.default_rng(np.random.SeedSequence([43,stream,4011,20261130]))
        flat=np.zeros(sum(a.size for a in w.values()),dtype=bool);flat[rng.choice(len(flat),n,replace=False)]=True
        i=0
        for k,a in w.items():masks[k]=flat[i:i+a.size].reshape(a.shape).copy();i+=a.size
    return masks

def batch(w,x,y,groups,arng):
    B0=len(x);x=np.repeat(x,groups,axis=0);y=np.repeat(y,groups,axis=0);B=len(x)
    p,_,ca=base.forward(w,x,4,cache=True)
    a=(arng.random(p.shape)<p).astype(np.int64)
    wins=np.all(a==y,axis=1);assert np.array_equal(wins,[base.verify(u,v) for u,v in zip(x,a)])
    scores=wins.reshape(B0,groups).astype('f');adv=(scores-scores.mean(1,keepdims=True)).reshape(-1)
    dl=(p-a.astype('f'))*adv[:,None]/B
    g=base.backward(w,ca,dl)
    return g,{'attempts':B,'wins':int(wins.sum()),'mixed':int(np.sum((scores.sum(1)>0)&(scores.sum(1)<groups))),
              'forward_ticks':4*B,'backward_ticks':4*B,'forward_node_ticks':4*B*x.shape[1],'backward_node_ticks':4*B*x.shape[1]}

def masked_update(w,m,v,g,t,lr,mask,initial):
    masked={k:np.where(mask[k],g[k],0.).astype('f') for k in g}
    gn=base.update(w,m,v,masked,t,lr)
    for k in w:
        blocked=~mask[k]
        assert np.array_equal(w[k][blocked],initial[k][blocked]),k
        assert np.count_nonzero(m[k][blocked])==0 and np.count_nonzero(v[k][blocked])==0
    return gn

def evaluate(w,n):
    out={}
    for width in range(1,6):
        for kind in ('random','propagate'):
            out[f'{width}-{kind}']=base.evaluate(w,width,kind,[4,6],n,94000+width+int(kind=='propagate')*1000)
    for width in (8,16,32):
        for i,kind in enumerate(('random','balanced','propagate')):
            out[f'{width}-{kind}']=base.evaluate(w,width,kind,[4,6,12,32,64],n,94000+width+i*1000)
    return out

def run(a):
    start=time.monotonic();n,f,doc=donors(a.stream);w=hybrid(n,f);initial={k:z.copy() for k,z in w.items()}
    m={k:np.zeros_like(z) for k,z in w.items()};v={k:np.zeros_like(z) for k,z in w.items()}
    mask=make_mask(w,a.mode,a.stream)
    rng=[np.random.default_rng(np.random.SeedSequence([43,a.stream,j,4044])) for j in range(2)]
    trng,arng=rng;start_rng=rng_hash(rng);task_digest=hashlib.sha256()
    before=evaluate(w,a.eval_n);original_noise=evaluate(n,a.eval_n);hist=[]
    counts={k:0 for k in ('attempts','wins','mixed','forward_ticks','backward_ticks','forward_node_ticks','backward_node_ticks')}
    widths={str(i):0 for i in range(1,6)}
    for t in range(1,a.updates+1):
        width=int(trng.integers(1,6));widths[str(width)]+=1
        x,y=base.tasks(trng,24,width,'random');task_digest.update(x.tobytes());task_digest.update(y.tobytes())
        g,c=batch(w,x,y,16,arng);gn=masked_update(w,m,v,g,t,.003,mask,initial)
        for k in counts:counts[k]+=c[k]
        if t in (1,10,50,100,200,400,a.updates):
            hist.append({'step':t,'masked_grad_norm':gn,'counts':dict(counts),
                'native5':base.evaluate(w,5,'random',[4,6],a.eval_n,94005),
                'native3':base.evaluate(w,3,'random',[4,6],a.eval_n,94003),
                'extended32':base.evaluate(w,32,'random',[64],a.eval_n,94032)})
    out={'config':vars(a),'donor_sha256':{k:doc[k]['sha256'] for k in ('fixed','noise30')},
         'initial_hash':digest(initial),'mask_hash':digest(mask),'mask':arrays(mask),
         'trainable_count':sum(int(z.sum()) for z in mask.values()),'total_params':sum(z.size for z in mask.values()),
         'initial_rng_hash':start_rng,'final_rng_hash':rng_hash(rng),'final_rng_states':[r.bit_generator.state for r in rng],
         'task_stream_hash':task_digest.hexdigest(),'widths':widths,'counts':counts,'history':hist,
         'before':before,'original_noise':original_noise,'eval':evaluate(w,a.eval_n),
         'weights':arrays(w),'optimizer':{'step':a.updates,'m':arrays(m),'v':arrays(v)},
         'final_state_hash':base.hash_state(w,m,v),'elapsed_s':time.monotonic()-start}
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2)+'\n')
    print(a.mode,a.stream,{f'{w}/{k}':round(out['eval'][f'{w}-random'][str(k)]['exact'],4) for w,k in [(3,4),(5,4),(5,6),(32,64)]},flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--stream',type=int,choices=STREAMS,required=True)
    p.add_argument('--eval-n',type=int,default=256);p.add_argument('--updates',type=int,default=600);p.add_argument('--out',required=True)
    a=p.parse_args();assert a.updates>0;run(a)
