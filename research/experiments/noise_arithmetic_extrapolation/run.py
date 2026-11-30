import argparse,json,hashlib
from pathlib import Path
import numpy as np
import carry
def bank(width,kind,n,seed):
    rng=np.random.default_rng(seed)
    a=rng.integers(2,size=(n,width));b=rng.integers(2,size=(n,width));cin=rng.integers(2,size=n)
    lag=rng.integers(width+1,size=n) if kind=='balanced' else np.full(n,width)
    y=np.arange(n)%2;rng.shuffle(y)
    for i,k in enumerate(lag):
        if k:b[i,width-k:]=1-a[i,width-k:]
        if k==width:cin[i]=y[i]
        else:a[i,width-1-k]=b[i,width-1-k]=y[i]
    x=np.zeros((n,width+1,4),'f');x[:,1:,0]=a;x[:,1:,1]=b;x[:,0,2]=1;x[:,0,3]=cin
    integers=[int(sum(int(v)<<j for j,v in enumerate(aa))+sum(int(v)<<j for j,v in enumerate(bb))+int(ci)>=1<<width) for aa,bb,ci in zip(a,b,cin)]
    assert np.array_equal(y,integers) and np.array_equal(y,[carry.scalar_verify(row) for row in x])
    return x,y
def sweep(w,x,y,ticks,seed):
    # Unroll once, retain specified readouts (same deterministic recurrence).
    h=np.zeros((len(x),x.shape[1],len(w['out'])),'f');bx=x@w['obs']+w['bias'];u=np.random.default_rng(seed).random(len(x));res={}
    for t in range(1,max(ticks)+1):
        near=np.zeros_like(h);near[:,1:]=h[:,:-1]
        h=np.tanh(h@w['self']+near@w['near']+bx)
        if t in ticks:
            p=carry.sigmoid(h[:,-1]@w['out']+w['ob'][0])
            res[str(t)]={'exact':float(np.where(y,p,1-p).mean()),'sampled':int(((u<p)==y).sum()),'greedy':int(((p>.5)==y).sum()),'total':len(y)}
    return res
def main(a):
    f=Path(a.source);data=json.loads(f.read_text());w={k:np.array(v,'f') for k,v in data['weights'].items()};res={}
    for width in (64,128,256):
        for kind in ('balanced','propagate'):
            seed=1009000+width*10+int(kind=='propagate')
            x,y=bank(width,kind,128,seed);res[f'{width}-{kind}']=sweep(w,x,y,[6,width+1,2*width,4*width+4],seed+1)
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps({'mode':data['mode'],'seed':data['seed'],'source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'eval':res},indent=2))
    print(data['mode'],data['seed'],res['256-propagate'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--out',required=True);main(p.parse_args())
