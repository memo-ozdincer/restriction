"""Random program comparison, independent vs shared selector-input pair."""
from __future__ import annotations
import json,time,argparse
from pathlib import Path
import numpy as np
from run import check,evaluate_expression,square_ok,independent_verify,TRAIN,HOLDOUT,LENGTHS,OPS,sample
BASE=("row","col","n","k","0","1","2","3","4","5")
LENS=tuple(x for j in range(3) for x in (len(OPS),len(BASE)+j,len(BASE)+j))
def expr(seq,n,k):
    b=len(seq);row,col=np.indices((n,n),dtype=np.int64);shape=(b,n,n)
    regs=[np.broadcast_to(a,shape) for a in (row,col,np.int64(n),np.int64(k),*map(np.int64,range(6)))]
    for j in range(3):
        op=seq[:,3*j];aa=seq[:,3*j+1];bb=seq[:,3*j+2]
        stack=np.stack(regs,axis=1);a=stack[np.arange(b),aa];c=stack[np.arange(b),bb]
        out=np.empty(shape,dtype=np.int64)
        for t in range(len(OPS)):
            mask=op==t
            if not mask.any():continue
            x,y=a[mask],c[mask]
            if t==0:v=x+y
            elif t==1:v=x-y
            elif t==2:v=x*y
            elif t==3:v=x//np.where(y==0,1,y)
            elif t==4:v=x%np.where(y==0,1,np.abs(y))
            elif t==5:v=np.minimum(x,y)
            elif t==6:v=np.maximum(x,y)
            else:v=np.abs(x-y)
            out[mask]=np.clip(v,-1_000_000,1_000_000)
        regs.append(out)
    return regs[-1]%n
def shared_check(seq,n):
    a,b=expr(seq,n,0),expr(seq,n,1); ok=square_ok(a,n)&square_ok(b,n)
    if ok.any():ok[np.flatnonzero(ok)]=np.all(np.sort((a[ok]*n+b[ok]).reshape(-1,n*n),axis=1)==np.arange(n*n),axis=1)
    return ok
def scalar(seq,n):
    def eval_cell(i,j,k):
        r=[i,j,n,k,*range(6)]
        for t in range(3):
            op,a,b=seq[t*3:t*3+3];x,y=r[a],r[b]
            v=(x+y,x-y,x*y,x//(y or 1),x%(abs(y) or 1),min(x,y),max(x,y),abs(x-y))[op]
            r.append(max(-1000000,min(1000000,v)))
        return r[-1]%n
    grids=[[[eval_cell(i,j,k) for j in range(n)]for i in range(n)]for k in (0,1)]
    target=set(range(n))
    for g in grids:
        if not all(set(r)==target for r in g) or not all(set(c)==target for c in zip(*g)):return False
        if {g[i][i] for i in range(n)}!=target or {g[i][n-1-i] for i in range(n)}!=target:return False
    a,b=grids
    return len({(a[i][j],b[i][j]) for i in range(n) for j in range(n)})==n*n
def test():
    w=np.array([0,3,6,2,10,1,0,0,11]) # expression row+(k+2)*col; verifier-only witness
    for n in TRAIN+HOLDOUT:assert shared_check(w[None,:],n)[0] and scalar(w.tolist(),n)
    rng=np.random.default_rng(0)
    x=sample([np.ones(k)/k for k in LENS],50,rng)
    assert list(shared_check(x,5))==[scalar(s.tolist(),5) for s in x]
def run(mode,seed):
    rng=np.random.default_rng(seed);t=time.monotonic()
    lengths=LENS if mode=='shared' else LENGTHS
    probs=[np.ones(k)/k for k in lengths]; accepted=[];fn=shared_check if mode=='shared' else check
    audit=scalar if mode=='shared' else independent_verify
    for i in range(1024):
        x=sample(probs,512,rng); good=fn(x,5)
        for z in np.flatnonzero(good):
            s=x[z].tolist(); assert audit(s,5)
            accepted.append(dict(program=s,call=i*512+int(z)+1,eval={str(n):audit(s,n) for n in TRAIN+HOLDOUT}))
    return dict(mode=mode,seed=seed,calls=524288,hits=len(accepted),full_bank_hits=sum(all(x["eval"].values()) for x in accepted),accepted=accepted,elapsed=time.monotonic()-t)
if __name__=='__main__':
    test();p=argparse.ArgumentParser();p.add_argument('--mode',choices=('shared','independent'),required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--output',required=True);a=p.parse_args()
    r=run(a.mode,a.seed);Path(a.output).write_text(json.dumps(r,indent=2))
    print({k:v for k,v in r.items() if k!='accepted'},flush=True)
