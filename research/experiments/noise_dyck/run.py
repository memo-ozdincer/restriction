#!/usr/bin/env python3
"""Exact Dyck-1 recognition trained with terminal-only REINFORCE."""
import argparse, hashlib, json, math, time
from pathlib import Path
import numpy as np

MODES=('fixed','noise10','noise30','logit')
SIGMA={'noise10':.1,'noise30':.3}
TICKS=11
from functools import lru_cache
import itertools

@lru_cache(None)
def completions(rem,d):
    if rem==0:return int(d==0)
    if d<0 or d>rem or (rem-d)%2:return 0
    return completions(rem-1,d+1)+(completions(rem-1,d-1) if d else 0)

def positive(rng,width):
    d=0;result=[]
    for rem in range(width,0,-1):
        plus=completions(rem-1,d+1);minus=completions(rem-1,d-1) if d else 0
        b=int(rng.random()<plus/(plus+minus));result.append(b);d+=2*b-1
    return result

def stack_verify(bits):
    stack=[]
    for b in bits:
        if b:stack.append(1)
        elif stack:stack.pop()
        else:return 0
    return int(not stack)

@lru_cache(None)
def pool(width):
    rows=[z for z in itertools.product(range(2),repeat=width) if sum(z)==width//2 and z[0]==1 and z[-1]==0]
    return tuple(np.array([z for z in rows if stack_verify(z)==k],dtype=np.int64) for k in (0,1))

def tasks(rng,n,width,kind='balanced'):
    assert n%2==0 and width%2==0
    y=np.arange(n)%2;rng.shuffle(y);raw=np.zeros((n,width),np.int64)
    if kind=='prefix':
        # Matched pairs: same valid suffix and balanced-length prefixes;
        # one prefix invalid, one valid. No finite suffix-only heuristic
        # can distinguish beyond the first six symbols.
        for neg,pos in zip(np.flatnonzero(y==0),np.flatnonzero(y==1)):
            tail=positive(rng,width-6)
            raw[neg]=np.r_[pool(6)[0][rng.integers(len(pool(6)[0]))],tail]
            raw[pos]=np.r_[pool(6)[1][rng.integers(len(pool(6)[1]))],tail]
    else:
        for i,k in enumerate(y):
            if kind=='deep':
                # Positive nested string; negative crosses below zero by moving
                # one open after the initial closing run (both equal counts).
                half=width//2;row=[1]*half+[0]*half
                if not k:row=[1]*(half-2)+[0]*(half-1)+[1,1,0]
                raw[i]=row
            elif width<=12:
                p=pool(width)[k];raw[i]=p[rng.integers(len(p))]
            elif k:raw[i]=positive(rng,width)
            else:
                while True:
                    mid=np.array([1]*(width//2-1)+[0]*(width//2-1));rng.shuffle(mid);row=np.r_[1,mid,0]
                    if not stack_verify(row):raw[i]=row;break
    assert np.array_equal(np.array([stack_verify(z) for z in raw]),y)
    bal=2*raw-1
    assert np.array_equal((bal.cumsum(1)>=0).all(1).astype(int),y)
    x=np.zeros((n,width+1,3),np.float32)
    x[:,0,2]=1;x[:,1:,0]=raw;x[:,1:,1]=1-raw
    return x,y

def scalar_verify(x):return stack_verify(x[1:,0].astype(int))

def init(rng,c):
    return {'self':rng.normal(0,.3/math.sqrt(c),(c,c)).astype('f'),
            'near':rng.normal(0,.3/math.sqrt(c),(c,c)).astype('f'),
            'obs':rng.normal(0,.4,(3,c)).astype('f'),'bias':np.zeros(c,'f'),
            'out':rng.normal(0,.3/math.sqrt(c),c).astype('f'),'ob':np.zeros(1,'f')}

def sigmoid(x):
    return np.exp(-np.logaddexp(0.,-x))

def forward(w,x,ticks,noise=None,cache=False,logit_noise=None):
    B,N,_=x.shape; C=len(w['out'])
    h=np.zeros((B,N,C),'f'); bx=x@w['obs']+w['bias']; history=[]
    for t in range(ticks):
        prev=h
        near=np.zeros_like(h); near[:,1:]=h[:,:-1]
        z=np.tanh(prev@w['self']+near@w['near']+bx)
        if cache: history.append((prev,near,z))
        h=z if noise is None else z+noise[t]
    logits=h[:,-1]@w['out']+w['ob'][0]
    if logit_noise is not None: logits=logits+logit_noise
    return sigmoid(logits),logits,(history,x,h[:,-1])

def backward(w,ca,dl):
    history,x,last=ca
    C=len(w['out']); grads={k:np.zeros_like(v) for k,v in w.items()}
    grads['out']=last.T@dl;grads['ob'][0]=dl.sum()
    dh=np.zeros((len(x),x.shape[1],C),'f');dh[:,-1]=dl[:,None]*w['out']
    for prev,near,z in reversed(history):
        raw=dh*(1-z*z);flat=raw.reshape(-1,C)
        grads['self']+=prev.reshape(-1,C).T@flat
        grads['near']+=near.reshape(-1,C).T@flat
        grads['obs']+=x.reshape(-1,3).T@flat
        grads['bias']+=flat.sum(axis=0)
        dh=raw@w['self'].T
        dh[:,:-1]+=raw[:,1:]@w['near'].T
    return grads

def update(w,m,v,g,t,lr):
    norm=math.sqrt(sum(float(np.sum(u*u)) for u in g.values()));scale=min(1.,1/max(norm,1e-12))
    for k in w:
        grad=g[k]*scale;m[k]=.9*m[k]+.1*grad;v[k]=.999*v[k]+.001*grad*grad
        w[k]-=lr*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
    return norm

def batch(w,x,y,groups,mode,act_rng,noise_rng):
    x=np.repeat(x,groups,axis=0);y=np.repeat(y,groups)
    B=len(x); C=len(w['out'])
    # Common calibration work in every arm; noise drawn from paired dedicated stream.
    eps=noise_rng.standard_normal((TICKS,B,x.shape[1],C),dtype=np.float32)
    u=noise_rng.standard_normal(B,dtype=np.float32)
    _,clean,_=forward(w,x,TICKS)
    _,perturbed,_=forward(w,x,TICKS,.3*eps)
    rms=float(np.sqrt(np.mean((perturbed-clean)**2)))
    noise=SIGMA[mode]*eps if mode in SIGMA else None
    p,_,ca=forward(w,x,TICKS,noise,True,u*rms if mode=='logit' else None)
    acts=(act_rng.random(B)<p).astype(np.int64)
    ver=np.array([scalar_verify(z) for z in x])
    assert np.array_equal(ver,y)
    r=(acts==y).astype('f').reshape(-1,groups)
    adv=(r-r.mean(axis=1,keepdims=True)).reshape(-1)
    dl=(p-acts.astype('f'))*adv/B
    g=backward(w,ca,dl)
    return g,{'attempts':B,'wins':int(r.sum()),'mixed_groups':int(np.sum((r.sum(axis=1)>0)&(r.sum(axis=1)<groups))),
              'forward_ticks':3*TICKS*B,'backward_ticks':TICKS*B,'node_ticks':4*TICKS*B*x.shape[1],'calibration_rms':rms}

def ev(w,width,kind,ticks,n,seed):
    bank_rng=np.random.default_rng(seed);x,y=tasks(bank_rng,n,width,kind)
    ver=np.array([scalar_verify(z) for z in x]);assert np.array_equal(ver,y)
    out={}
    # Same independently sampled actions at all thinking budgets.
    u=np.random.default_rng(seed+45678).random(n)
    for tick in ticks:
        p,_,_=forward(w,x,tick)
        out[str(tick)]={'exact':float(np.where(y,p,1-p).mean()),'sampled':int(np.sum((u<p)==ver)),'total':n,
                        'greedy':int(np.sum((p>.5)==ver))}
    return out

def hash_state(w,m,v):
    return hashlib.sha256(b''.join(a.tobytes() for d in (w,m,v) for a in d.values())).hexdigest()

def train(args):
    start=time.monotonic()
    trng=np.random.default_rng(args.seed+10000);arng=np.random.default_rng(args.seed+20000);nrng=np.random.default_rng(args.seed+30000)
    w=init(np.random.default_rng(args.seed),args.channels);m={k:np.zeros_like(v) for k,v in w.items()};v={k:np.zeros_like(z) for k,z in w.items()}
    ih=hash_state(w,m,v); fork=None;hist=[];tot={k:0 for k in ('attempts','wins','mixed_groups','forward_ticks','backward_ticks','node_ticks')}
    for j in range(1,args.updates+1):
        width=6+2*int(trng.integers(3));x,y=tasks(trng,args.batch,width)
        mode='fixed' if j<=args.prefix else args.mode
        g,s=batch(w,x,y,args.groups,mode,arng,nrng);gn=update(w,m,v,g,j,args.lr)
        for k in tot:tot[k]+=s[k]
        if j==args.prefix: fork=hash_state(w,m,v)
        if j in (args.prefix,args.updates) or j%100==0:
            hist.append(dict(update=j,native={str(k):ev(w,k,'balanced',[TICKS],args.eval_n,90101+k)[str(TICKS)] for k in (6,8,10)},grad_norm=gn,
                             calibration_rms=s['calibration_rms'],train=dict(tot)))
    evals={}
    if args.qualify:
        result=dict(mode=args.mode,seed=args.seed,history=hist,counts=tot,weights={k:u.tolist() for k,u in w.items()},seconds=time.monotonic()-start)
        Path(args.out).parent.mkdir(parents=True,exist_ok=True);Path(args.out).write_text(json.dumps(result,indent=2)+'\n');print(args.seed,hist[-1]['native'],flush=True);return
    for width in (6,8,10,12,16,32,64):
        for kind in ('balanced','deep','prefix'):
            evals[f'{width}-{kind}']=ev(w,width,kind,sorted(set([TICKS,width+1,2*width+2,4*width+4])),args.eval_n,90000+width+1000*('balanced','deep','prefix').index(kind))
    result=dict(mode=args.mode,seed=args.seed,config=vars(args),initial_hash=ih,fork_hash=fork,history=hist,counts=tot,
                eval=evals,weights={k:u.tolist() for k,u in w.items()},seconds=time.monotonic()-start)
    path=Path(args.out);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(result,indent=2)+'\n')
    print(args.mode,args.seed,round(result['seconds'],2),{k:round(v[str(2*int(k.split('-')[0])+2)]['exact'],3) for k,v in evals.items() if k.endswith('balanced')},flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--out',required=True)
    p.add_argument('--updates',type=int,default=4000);p.add_argument('--prefix',type=int,default=2500);p.add_argument('--batch',type=int,default=32)
    p.add_argument('--groups',type=int,default=4);p.add_argument('--channels',type=int,default=16);p.add_argument('--lr',type=float,default=.003)
    p.add_argument('--eval-n',type=int,default=128)
    p.add_argument('--qualify',action='store_true');args=p.parse_args();assert 0<args.prefix<args.updates and args.groups>1
    train(args)
if __name__=='__main__':main()
