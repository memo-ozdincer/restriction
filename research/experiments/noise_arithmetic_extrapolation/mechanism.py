"""Frozen matched-pair carry transmission diagnostics; no RL or fitting."""
import json,hashlib
from pathlib import Path
import numpy as np
import carry
ROOT=Path(__file__).resolve().parent
SRC=ROOT.parent/'noise_aggressive_panel/results/noise_cross_domain/results'
W=64;T=256;N=32
DIST=(0,1,2,4,8,16,24,32,47,64)
TICKS=(6,16,32,48,64,96,128,192,256)

def pairbank(source):
    rng=np.random.default_rng(104920+source)
    x=np.zeros((N,W+1,4),'f');x[:,0,2]=1;x[:,0,3]=rng.integers(2,size=N)
    a=rng.integers(2,size=(N,W));x[:,1:,0]=a;x[:,1:,1]=1-a
    xa=x.copy();xb=x.copy()
    if source==0:xa[:,0,3]=0;xb[:,0,3]=1
    else:
        # Common random prefix (same under both labels), with non-propagate
        # columns permitted; the edited column resets carry by generation.
        prev=rng.integers(2,size=(N,source-1,2))
        xa[:,1:source,:2]=prev;xb[:,1:source,:2]=prev
        xa[:,source,:2]=0;xb[:,source,:2]=1
    def labels(x):
        y=np.zeros((len(x),W+1),int)
        for i,b in enumerate(x):
            v=int(b[0,3]);aa=bb=0;y[i,0]=v
            for j in range(1,W+1):
                a,z=map(int,b[j,:2]);v=(a+z+v)//2;aa+=a<<(j-1);bb+=z<<(j-1);y[i,j]=v
                assert v==int(aa+bb+int(b[0,3])>=1<<j)
            assert v==carry.scalar_verify(b)
        return y
    ya,yb=labels(xa),labels(xb)
    assert np.all(ya[:,source:]==0) and np.all(yb[:,source:]==1)
    return xa,xb,ya,yb

def run(w,source):
    xa,xb,ya,yb=pairbank(source);x=np.concatenate((xa,xb));y=np.concatenate((ya,yb))
    h=np.zeros((2*N,W+1,len(w['out'])),'f');f=x@w['obs']+w['bias']
    pulse=None;rand=None;pf=f[:N];rng=np.random.default_rng(12482+source)
    ds=[d for d in DIST if d+source<=W];ix=np.array(ds)+source
    hit=[];signed=[];rows=[]
    def step(h,b):
        near=np.zeros_like(h);near[:,1:]=h[:,:-1]
        return np.tanh(h@w['self']+near@w['near']+b)
    def logits(h):return h@w['out']+w['ob'][0]
    for t in range(1,T+1):
        h=step(h,f);z=logits(h);za,zb=z[:N],z[N:]
        pair=(za<0)&(zb>0);hit.append(pair[:,ix]);signed.append((zb-za)[:,ix])
        if t==6:
            delta=h[N:,source]-h[:N,source];pulse=h[:N].copy();pulse[:,source]+=delta
            v=rng.normal(size=delta.shape).astype('f');v/=np.linalg.norm(v,axis=1,keepdims=True)
            rand=h[:N].copy();rand[:,source]+=v*np.linalg.norm(delta,axis=1,keepdims=True)
        elif t>6:pulse=step(pulse,pf);rand=step(rand,pf)
        if t in TICKS:
            d=np.linalg.norm(h[N:]-h[:N],axis=-1)
            # sign, expected native readout performance, paired margin, task signal
            row={'tick':t,'pair_correct':{str(k):float(pair[:,j].mean()) for k,j in zip(ds,ix)},
                 'native_correct_all_suffix':float(np.mean((z[:,source:]>0)==y[:,source:])),
                 'native_expected_all_suffix':float(np.mean(carry.sigmoid(z[:,source:]*(2*y[:,source:]-1)))),
                 'margin':{str(k):float((zb[:,j]-za[:,j]).mean()) for k,j in zip(ds,ix)},
                 'hidden_delta':{str(k):float(d[:,j].mean()) for k,j in zip(ds,ix)}}
            if t>=6:
                p=logits(pulse)-za;r=logits(rand)-za
                row['pulse_margin']={str(k):float(p[:,j].mean()) for k,j in zip(ds,ix)}
                row['random_abs_margin']={str(k):float(np.abs(r[:,j]).mean()) for k,j in zip(ds,ix)}
                row['pulse_positive_sign']={str(k):float((logits(pulse)[:,j]>0).mean()) for k,j in zip(ds,ix)}
            rows.append(row)
    hits=np.array(hit);sg=np.asarray(signed)
    durable=np.logical_and.accumulate(hits[::-1],axis=0)[::-1]
    first=np.where(durable.any(0),durable.argmax(0)+1,T+1)
    arr=np.where((np.abs(sg)>1e-5).any(0),(np.abs(sg)>1e-5).argmax(0)+1,T+1)
    # No causal influence can leave source before t=1 + distance.
    assert all(np.all(arr[:,i]>=d+1) for i,d in enumerate(ds))
    return {'source':source,'distances':ds,'records':rows,
            'durable':{str(k):{'fraction':float((first[:,i]<=T).mean()),'median_censored':float(np.median(first[:,i])),'min':int(first[:,i].min())} for i,k in enumerate(ds)},
            'first_detectable_margin':{str(k):float(np.median(arr[:,i])) for i,k in enumerate(ds)}}

def main():
    out={}
    for mode in ('fixed','noise03','noise10','noise30','logit'):
      for seed in range(42,46):
        f=SRC/f'{mode}-{seed}.json';w={k:np.asarray(v,'f') for k,v in json.loads(f.read_text())['weights'].items()}
        r={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'boundary':run(w,0),'generated':run(w,17)};out[f.stem]=r
        print(f.stem,[(k,x['durable'][str(x['distances'][-1])]) for k,x in r.items() if k!='sha256'],flush=True)
    (ROOT/'mechanism.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
if __name__=='__main__':main()
