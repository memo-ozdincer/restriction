"""Frozen-policy exact recurrence; never used by training."""
import argparse, json, hashlib, time, numpy as np
from pathlib import Path
from multiprocessing import get_context
from concurrent.futures import ProcessPoolExecutor
import baseline as b
from run import setup

def policy(seed,path):
    p=b.Policy(seed)
    with np.load(path) as z:p.w=[z[f'w{i}'] for i in range(4)]
    return p

def matrix(p):
    m=np.concatenate([p.probs(np.arange(i,min(i+8192,len(b.ST)))) for i in range(0,len(b.ST),8192)]).astype(np.float64)
    m/=m.sum(1,keepdims=True)
    return m

def backward(P,target,horizon=64):
    N=len(b.ST); masked=b.T.copy();masked[masked<0]=N
    V=np.zeros((horizon+1,N+1),np.float64)
    V[:,np.flatnonzero(target)]=1
    for h in range(1,horizon+1):
        V[h,:N]=(P*V[h-1,masked]).sum(1)
        V[h,np.flatnonzero(target)]=1
    return V

def exact_gradient(p,P,V,roots,weights):
    N=len(b.ST); H=len(V)-1; target=b.L==2
    masked=b.T.copy();masked[masked<0]=N
    f=np.zeros(N,np.float64);np.add.at(f,roots,weights);f[target]=0.
    dl=np.zeros_like(P)
    for h in range(H,0,-1):
        active=np.flatnonzero(f>0)
        pi=P[active]
        mass=f[active,None]*pi
        dl[active]+=mass*(V[h-1,masked[active]]-V[h,active,None])
        f=np.bincount(masked[active].ravel(),weights=mass.ravel(),minlength=N+1)[:N]
        f[target]=0.
    g=[np.zeros_like(w,dtype=np.float64) for w in p.w]
    for i in range(0,N,8192):
        ids=np.arange(i,min(i+8192,N));ids=ids[(dl[ids]!=0).any(1)]
        if not len(ids):continue
        _,x,h=p.probs(ids,True)
        z=dl[ids]
        g[2]+=h.T@z;g[3]+=z.sum(0)
        u=(z@p.w[2].T)*(1-h*h)
        g[0]+=x.T@u;g[1]+=u.sum(0)
    return np.concatenate([v.ravel() for v in g])

def audit_seed(arg):
    seed,out=arg
    start=time.monotonic()
    roots=[t['root'] for t in b.BANK if t['split']=='test' and t['label']=='barrier']
    hard=[t['root'] for t in b.BANK if t['split']=='train' and t['label']!='moderate']
    moderate=[t['root'] for t in b.BANK if t['split']=='train' and t['label']=='moderate']
    train=hard+moderate
    ww=[.5/len(hard)]*len(hard)+[.5/len(moderate)]*len(moderate)
    outrows={}
    for arm in ('common','ordinary','projected'):
        p=policy(seed,out/f'seed{seed}-{arm}.npz'); P=matrix(p)
        V=backward(P,b.L==2); entry=backward(P,b.LOW>=0)[-1]
        rows=[]
        for t in b.BANK:
            root=t['root']
            rows.append(dict(root=root,split=t['split'],label=t['label'],success=float(V[-1,root]),entry=float(entry[root]),conditional=float(V[-1,root]/entry[root]) if entry[root]>0 else None))
        d=dict(rows=rows)
        if arm=='common':
            g=exact_gradient(p,P,V,train,ww)
            gnorm=np.linalg.norm(g)
            a=[]
            for r in roots:
                gg=exact_gradient(p,P,V,[r],[1.])
                nn=np.linalg.norm(gg)
                cosine=float(g@gg/gnorm/nn) if gnorm*nn else None
                a.append(dict(root=r,train_norm=float(gnorm),heldout_norm=float(nn),cosine=cosine,dot=float(g@gg)))
            d['gradient_alignment']=a
        outrows[arm]=d
        del V,P,entry
    (out/f'audit-seed{seed}.json').write_text(json.dumps(outrows,indent=2))
    print('audited',seed,time.monotonic()-start,flush=True)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--seeds',nargs='+',type=int,default=[42,43,44,45]);args=ap.parse_args()
    h=setup();assert h==json.loads((args.out/'metadata.json').read_text())['graph_sha256']
    with ProcessPoolExecutor(4,mp_context=get_context('fork')) as p:
        list(p.map(audit_seed,[(s,args.out) for s in args.seeds]))
if __name__=='__main__':main()
