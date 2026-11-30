#!/usr/bin/env python3
"""Exact binary arithmetic carry-out, trained only with terminal REINFORCE."""
import argparse, hashlib, json, math, time
from pathlib import Path
import numpy as np

MODES=('fixed','noise03','noise10','noise30','logit')
SIGMA={'noise03':.03,'noise10':.1,'noise30':.3}

def tasks(rng,n,width,kind='balanced'):
    a=rng.integers(2,size=(n,width),dtype=np.int64)
    b=rng.integers(2,size=(n,width),dtype=np.int64)
    cin=rng.integers(2,size=n,dtype=np.int64)
    if kind!='random':
        lag=rng.integers(width+1,size=n) if kind=='balanced' else np.full(n,width)
        target=rng.integers(2,size=n)
        for i,k in enumerate(lag):
            if k: b[i,width-k:]=1-a[i,width-k:]
            if k==width: cin[i]=target[i]
            else: a[i,width-1-k]=b[i,width-1-k]=target[i]
    shifts=np.arange(width,dtype=np.int64)
    total=(a<<shifts).sum(axis=1)+(b<<shifts).sum(axis=1)+cin
    y=(total>=2**width).astype(np.int64)
    if kind!='random': assert np.array_equal(y,target)
    x=np.zeros((n,width+1,4),np.float32)
    x[:,1:,0]=a; x[:,1:,1]=b; x[:,0,2]=1; x[:,0,3]=cin
    return x,y

def scalar_verify(x):
    # Independent Python ripple arithmetic, not integer vectorized addition.
    carry=int(x[0,3])
    for a,b,_,_ in x[1:]:
        carry=(int(a)+int(b)+carry)//2
    return carry

def init(rng,c):
    return {'self':rng.normal(0,.3/math.sqrt(c),(c,c)).astype('f'),
            'near':rng.normal(0,.3/math.sqrt(c),(c,c)).astype('f'),
            'obs':rng.normal(0,.4,(4,c)).astype('f'),'bias':np.zeros(c,'f'),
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
        grads['obs']+=x.reshape(-1,4).T@flat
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
    eps=noise_rng.standard_normal((6,B,x.shape[1],C),dtype=np.float32)
    u=noise_rng.standard_normal(B,dtype=np.float32)
    _,clean,_=forward(w,x,6)
    _,perturbed,_=forward(w,x,6,.1*eps)
    rms=float(np.sqrt(np.mean((perturbed-clean)**2)))
    noise=SIGMA[mode]*eps if mode in SIGMA else None
    p,_,ca=forward(w,x,6,noise,True,u*rms if mode=='logit' else None)
    acts=(act_rng.random(B)<p).astype(np.int64)
    ver=np.array([scalar_verify(z) for z in x])
    assert np.array_equal(ver,y)
    r=(acts==y).astype('f').reshape(-1,groups)
    adv=(r-r.mean(axis=1,keepdims=True)).reshape(-1)
    dl=(p-acts.astype('f'))*adv/B
    g=backward(w,ca,dl)
    return g,{'attempts':B,'wins':int(r.sum()),'mixed_groups':int(np.sum((r.sum(axis=1)>0)&(r.sum(axis=1)<groups))),
              'forward_ticks':18*B,'backward_ticks':6*B,'calibration_rms':rms}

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
    ih=hash_state(w,m,v); fork=None;hist=[];tot={k:0 for k in ('attempts','wins','mixed_groups','forward_ticks','backward_ticks')}
    for j in range(1,args.updates+1):
        x,y=tasks(trng,args.batch,5)
        mode='fixed' if j<=args.prefix else args.mode
        g,s=batch(w,x,y,args.groups,mode,arng,nrng);gn=update(w,m,v,g,j,args.lr)
        for k in tot:tot[k]+=s[k]
        if j==args.prefix: fork=hash_state(w,m,v)
        if j in (args.prefix,args.updates) or j%100==0:
            hist.append(dict(update=j,native=ev(w,5,'balanced',[6],args.eval_n,90101)['6'],grad_norm=gn,
                             calibration_rms=s['calibration_rms'],train=dict(tot)))
    evals={}
    for width in (5,8,16,32):
        for kind in ('balanced','random','propagate'):
            evals[f'{width}-{kind}']=ev(w,width,kind,[3,6,9,12,18,24,32,48,64],args.eval_n,90000+width+1000*('balanced','random','propagate').index(kind))
    result=dict(mode=args.mode,seed=args.seed,config=vars(args),initial_hash=ih,fork_hash=fork,history=hist,counts=tot,
                eval=evals,weights={k:u.tolist() for k,u in w.items()},seconds=time.monotonic()-start)
    path=Path(args.out);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(result,indent=2)+'\n')
    print(args.mode,args.seed,round(result['seconds'],2),{k:round(v['6' if k.startswith('5-') else '48']['exact'],3) for k,v in evals.items() if k.endswith('balanced')},flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--out',required=True)
    p.add_argument('--updates',type=int,default=1000);p.add_argument('--prefix',type=int,default=400);p.add_argument('--batch',type=int,default=32)
    p.add_argument('--groups',type=int,default=4);p.add_argument('--channels',type=int,default=12);p.add_argument('--lr',type=float,default=.003)
    p.add_argument('--eval-n',type=int,default=512)
    args=p.parse_args();assert 0<args.prefix<args.updates and args.groups>1
    train(args)
if __name__=='__main__':main()
