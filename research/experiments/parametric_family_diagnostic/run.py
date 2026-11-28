"""Tiny bounded arithmetic program search; no mathematical construction templates."""
from __future__ import annotations
import argparse, json, time
from pathlib import Path
import numpy as np

OPS=("ADD","SUB","MUL","DIV","MOD","MIN","MAX","ABS_DIFF")
BASE=("row","col","n","0","1","2","3","4","5")
NREG=len(BASE)
TRAIN=(5,7,11)
HOLDOUT=(13,17,19,25,35)
LENGTHS=tuple(x for _ in range(2) for j in range(3) for x in (len(OPS),NREG+j,NREG+j))
def sample(probs,b,rng):
    return np.stack([rng.choice(len(p),size=b,p=p) for p in probs],axis=1)
def evaluate_expression(seq,n):
    batch=len(seq); row,col=np.indices((n,n),dtype=np.int64)
    shape=(batch,n,n)
    registers=[np.broadcast_to(a,shape) for a in (row,col,np.int64(n),*map(np.int64,range(6)))]
    for j in range(3):
        op=seq[:,3*j]; aa=seq[:,3*j+1];bb=seq[:,3*j+2]
        stack=np.stack(registers,axis=1)
        a=stack[np.arange(batch),aa]; b=stack[np.arange(batch),bb]
        out=np.empty(shape,dtype=np.int64)
        for k in range(len(OPS)):
            mask=op==k
            if not mask.any():continue
            x,y=a[mask],b[mask]
            if k==0:v=x+y
            elif k==1:v=x-y
            elif k==2:v=x*y
            elif k==3:v=x//np.where(y==0,1,y)
            elif k==4:v=x%np.where(y==0,1,np.abs(y))
            elif k==5:v=np.minimum(x,y)
            elif k==6:v=np.maximum(x,y)
            else:v=np.abs(x-y)
            out[mask]=np.clip(v,-1_000_000,1_000_000)
        registers.append(out)
    return registers[-1]%n
def square_ok(a,n):
    target=np.arange(n)
    return (np.all(np.sort(a,axis=2)==target,axis=(1,2)) &
            np.all(np.sort(a,axis=1)==target[:,None],axis=(1,2)) &
            np.all(np.sort(np.diagonal(a,axis1=1,axis2=2),axis=1)==target,axis=1) &
            np.all(np.sort(np.diagonal(a[:,:,::-1],axis1=1,axis2=2),axis=1)==target,axis=1))
def check(seq,n):
    a=evaluate_expression(seq[:,:9],n);b=evaluate_expression(seq[:,9:],n)
    oks=square_ok(a,n)&square_ok(b,n)
    if oks.any():
        pair=a[oks]*n+b[oks]
        oks[np.flatnonzero(oks)]=np.all(np.sort(pair.reshape((-1,n*n)),axis=1)==np.arange(n*n),axis=1)
    return oks
def independent_verify(seq,n):
    # Independent scalar execution and set checks; audit only.
    def scalar(s,i,j):
        r=[i,j,n,*range(6)]
        for k in range(3):
            op,a,b=s[3*k:3*k+3];x,y=r[a],r[b]
            vals=(x+y,x-y,x*y,x//(y or 1),x%(abs(y) or 1),min(x,y),max(x,y),abs(x-y))
            r.append(min(1_000_000,max(-1_000_000,vals[op])))
        return r[-1]%n
    a=[[scalar(seq[:9],i,j) for j in range(n)]for i in range(n)]
    b=[[scalar(seq[9:],i,j) for j in range(n)]for i in range(n)]
    target=set(range(n))
    for g in (a,b):
        if any(set(row)!=target for row in g) or any(set(col)!=target for col in zip(*g)):
            return False
        if {g[i][i] for i in range(n)}!=target or {g[i][n-1-i] for i in range(n)}!=target:
            return False
    return len({(a[i][j],b[i][j]) for i in range(n) for j in range(n)})==n*n
def tests():
    # Explicit known witnesses, not policy templates.
    # x + 2*y and x + 3*y, followed by adding zero.
    s=np.array([2,1,5,0,0,9,0,10,3,2,1,6,0,0,9,0,10,3])
    for n in TRAIN+HOLDOUT:
        assert check(s[None,:],n)[0] and independent_verify(s.tolist(),n)
    rng=np.random.default_rng(123)
    probs=[np.ones(k)/k for k in LENGTHS]
    for n in (5,7):
        x=sample(probs,20,rng)
        assert list(check(x,n))==[independent_verify(z.tolist(),n) for z in x]
def describe(s):
    out=[]
    for q in (s[:9],s[9:]):
        names=list(BASE);a=[]
        for j in range(3):
            op,u,v=q[3*j:3*j+3]
            a.append([f"r{j}",OPS[op],names[u],names[v]])
            names.append(f"r{j}")
        out.append(a)
    return out
def bank_scores(seq,ns):
    # Chunk to bound memory even at n=35.
    return np.concatenate([np.stack([check(seq[z:z+128],n) for n in ns],axis=1) for z in range(0,len(seq),128)])
def run(mode,seed):
    start=time.monotonic(); rng=np.random.default_rng(seed)
    ns=(5,) if mode=="single" else TRAIN
    b=768 if mode=="single" else 256
    probs=[np.ones(k)/k for k in LENGTHS]
    best=None;bestscore=-1;first=None;calls=0;hist=[];allhits=0
    for g in range(125):
        x=sample(probs,b,rng); m=bank_scores(x,ns);score=m.sum(axis=1);calls+=b*len(ns)
        order=rng.permutation(b); order=order[np.argsort(-score[order],kind='stable')]
        if score[order[0]]>bestscore:
            bestscore=int(score[order[0]]);best=x[order[0]].tolist()
        hits=int((score==len(ns)).sum())
        allhits+=hits
        if hits and first is None:first=calls-b*len(ns)
        if mode!='random' and score.max()>0:
            elite=x[order[:max(1,b//10)]]
            for j,k in enumerate(LENGTHS):
                counts=np.bincount(elite[:,j],minlength=k)+0.3
                probs[j]=.8*probs[j]+.2*counts/counts.sum()
        hist.append({"generation":g,"calls":calls,"hit_programs":hits,"best":bestscore})
    assert calls==96000
    best_eval={str(n):independent_verify(best,n) for n in TRAIN+HOLDOUT}
    erng=np.random.default_rng(seed+58385); frozen=sample(probs,20_000,erng)
    scores=bank_scores(frozen,TRAIN+HOLDOUT)
    result=dict(mode=mode,seed=seed,calls=calls,all_training_hits=allhits,first_hit_batch_start=first,
       best_train_score=bestscore,best=best,best_program=describe(best),best_eval=best_eval,
       evaluation_calls=20000*len(TRAIN+HOLDOUT), frozen_per_task_hits=scores.sum(axis=0).tolist(),
       frozen_train_all=int(scores[:,:len(TRAIN)].all(axis=1).sum()),
       frozen_heldout_all=int(scores[:,len(TRAIN):].all(axis=1).sum()),
       frozen_all=int(scores.all(axis=1).sum()),history=hist,probabilities=[p.tolist() for p in probs],
       elapsed=time.monotonic()-start)
    # Independently replay every sampled frozen full-bank success, plus best.
    for z in np.flatnonzero(scores.all(axis=1)):
        assert all(independent_verify(frozen[z].tolist(),n) for n in TRAIN+HOLDOUT)
    result["independent_full_bank_successes_verified"]=int(scores.all(axis=1).sum())
    return result
if __name__=='__main__':
    tests();p=argparse.ArgumentParser();p.add_argument('--mode',choices=('random','single','family'),required=True)
    p.add_argument('--seed',type=int,required=True);p.add_argument('--output',required=True);a=p.parse_args()
    r=run(a.mode,a.seed);Path(a.output).write_text(json.dumps(r,indent=2))
    print({k:v for k,v in r.items() if k not in ['history','probabilities']},flush=True)
