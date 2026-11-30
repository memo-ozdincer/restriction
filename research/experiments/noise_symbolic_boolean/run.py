#!/usr/bin/env python3
"""Terminal-only RL of symbolic noncommuting permutation composition."""
import argparse, hashlib, json, math,time
from pathlib import Path
import numpy as np
OPS=np.array([[0,1],[1,0],[0,0],[1,1]],dtype=np.int64)
MODES=('fixed','noise10','noise30','logit')

def tasks(rng,n,width,kind='balanced'):
    start=rng.integers(2,size=n);op=rng.integers(4,size=(n,width))
    if kind in ('balanced','single'):
        lag=rng.integers(width+1,size=n) if kind=='balanced' else rng.integers(width,size=n)
        if kind=='single':op=rng.integers(2,size=(n,width))
        for i,k in enumerate(lag):
            if k:op[i,width-k:]=rng.integers(2,size=k)
            if k<width:op[i,width-k-1]=rng.integers(2,4)
    if kind=='toggle':op=rng.integers(2,size=(n,width))
    y=start.copy()
    for j in range(width):y=OPS[op[:,j],y]
    x=np.zeros((n,width+1,6),'f');x[np.arange(n),0,start+4]=1
    x[np.arange(n)[:,None],np.arange(1,width+1),op]=1
    return x,y

def verify(x):
    y=int(np.argmax(x[0,4:]));assert x[0,y+4]==1
    for row in x[1:]:
        op=int(np.argmax(row[:4]));assert row[op]==1
        if op==1:y=1-y
        elif op>=2:y=op-2
    return y

def init(rng,c):
    return {'self':rng.normal(0,.3/math.sqrt(c),(c,c)).astype('f'),'near':rng.normal(0,.3/math.sqrt(c),(c,c)).astype('f'),'obs':rng.normal(0,.4,(6,c)).astype('f'),'bias':np.zeros(c,'f'),'out':rng.normal(0,.3/math.sqrt(c),(c,2)).astype('f'),'ob':np.zeros(2,'f')}

def forward(w,x,ticks,noise=None,cache=False,logitnoise=None):
    B,N,_=x.shape;C=len(w['out']);h=np.zeros((B,N,C),'f');bx=x@w['obs']+w['bias'];hist=[]
    for t in range(ticks):
        prev=h;near=np.zeros_like(h);near[:,1:]=h[:,:-1]
        z=np.tanh(prev@w['self']+near@w['near']+bx)
        if cache:hist.append((prev,near,z))
        h=z if noise is None else z+noise[t]
    logits=h[:,-1]@w['out']+w['ob']
    if logitnoise is not None:logits=logits+logitnoise
    e=np.exp(logits-logits.max(1,keepdims=True));p=e/e.sum(1,keepdims=True)
    return p,logits,(hist,x,h[:,-1])

def backward(w,ca,dl):
    hist,x,last=ca;C=len(w['out']);g={k:np.zeros_like(v) for k,v in w.items()}
    g['out']=last.T@dl;g['ob']=dl.sum(0);dh=np.zeros((len(x),x.shape[1],C),'f');dh[:,-1]=dl@w['out'].T
    for prev,near,z in reversed(hist):
        raw=dh*(1-z*z);flat=raw.reshape(-1,C)
        g['self']+=prev.reshape(-1,C).T@flat;g['near']+=near.reshape(-1,C).T@flat;g['obs']+=x.reshape(-1,6).T@flat;g['bias']+=flat.sum(0)
        dh=raw@w['self'].T;dh[:,:-1]+=raw[:,1:]@w['near'].T
    return g

def update(w,m,v,g,t,lr):
    norm=math.sqrt(sum(float(np.sum(z*z)) for z in g.values()));scale=min(1.,1/max(norm,1e-12))
    for k in w:
        z=g[k]*scale;m[k]=.9*m[k]+.1*z;v[k]=.999*v[k]+.001*z*z
        w[k]-=lr*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
    return norm

def batch(w,x,y,nroll,mode,ar,pr):
    B=len(x)*nroll;x=np.repeat(x,nroll,axis=0);y=np.repeat(y,nroll);C=len(w['out'])
    eps=pr.standard_normal((6,B,x.shape[1],C),dtype='f');u=pr.standard_normal((B,2),dtype='f')
    _,clean,_=forward(w,x,6);_,pert,_=forward(w,x,6,.3*eps)
    diff=pert-clean;diff-=diff.mean(1,keepdims=True);scale=float(np.sqrt(np.mean(diff**2)*2.0))
    p,_,ca=forward(w,x,6,eps*float({'noise10':.1,'noise30':.3}[mode]) if mode in ('noise10','noise30') else None,True,u*scale if mode=='logit' else None)
    a=(ar.random(B)[:,None]>np.cumsum(p,axis=1)[:,:-1]).sum(1)
    labels=np.array([verify(z) for z in x]);assert np.array_equal(y,labels)
    r=(a==y).astype('f').reshape(-1,nroll);adv=(r-r.mean(1,keepdims=True)).reshape(-1)
    dl=p.copy();dl[np.arange(B),a]-=1;dl*=adv[:,None]/B
    return backward(w,ca,dl),dict(wins=int(r.sum()),attempts=B,mixed=int(np.sum((r.sum(1)>0)&(r.sum(1)<nroll))),forward_node_ticks=18*B*x.shape[1],backward_node_ticks=6*B*x.shape[1])

def evaluate(w,width,kind,ticks,n,seed):
    x,y=tasks(np.random.default_rng(seed),n,width,kind);assert np.array_equal(y,[verify(z) for z in x]);u=np.random.default_rng(seed+123456).random(n)
    out={}
    for t in ticks:
        p,_,_=forward(w,x,t)
        a=(u[:,None]>np.cumsum(p,axis=1)[:,:-1]).sum(1)
        out[str(t)]={'exact':float(p[np.arange(n),y].mean()),'sampled':int((a==y).sum()),'greedy':int((p.argmax(1)==y).sum()),'n':n}
    return out

def digest(w,m,v):return hashlib.sha256(b''.join(z.tobytes() for a in (w,m,v) for z in a.values())).hexdigest()

def run(a):
    t0=time.time();tr,ar,pr=[np.random.default_rng(a.seed+j) for j in (10000,20000,30000)];w=init(np.random.default_rng(a.seed),a.channels);m={k:np.zeros_like(z) for k,z in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};init_hash=digest(w,m,v);fork=None;hist=[];counts={k:0 for k in ('wins','attempts','mixed','forward_node_ticks','backward_node_ticks')}
    for i in range(1,a.updates+1):
        width=int(tr.integers(1,min(5,1+(i-1)//300)+1));x,y=tasks(tr,a.batch,width)
        g,c=batch(w,x,y,a.groups,'fixed' if i<=a.prefix else a.mode,ar,pr);update(w,m,v,g,i,a.lr)
        for k in counts:counts[k]+=c[k]
        if i==a.prefix:fork=digest(w,m,v)
        if i%200==0 or i==a.updates or i==a.prefix:hist.append(dict(update=i,W5=evaluate(w,5,'balanced',[6],a.eval_n,90101)['6'],counts=dict(counts)))
    ev={}
    for width in (5,8,16,32,64):
        for j,kind in enumerate(('balanced','random','toggle','single')):
            ev[f'{width}-{kind}']=evaluate(w,width,kind,sorted(set((6,width+1,2*width))),a.eval_n,90000+width+1000*j)
    d=dict(mode=a.mode,seed=a.seed,config=vars(a),initial_hash=init_hash,fork_hash=fork,history=hist,counts=counts,eval=ev,weights={k:z.tolist() for k,z in w.items()},seconds=time.time()-t0)
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2)+'\n');print(a.mode,a.seed,round(d['seconds'],2),{k:round(t[str(max(6,2*int(k.split('-')[0])))]['exact'],3) for k,t in ev.items() if k.endswith('balanced')},flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--updates',type=int,default=4000);p.add_argument('--prefix',type=int,default=2400);p.add_argument('--batch',type=int,default=32);p.add_argument('--groups',type=int,default=8);p.add_argument('--channels',type=int,default=16);p.add_argument('--lr',type=float,default=.003);p.add_argument('--eval-n',type=int,default=256);p.add_argument('--out',required=True);run(p.parse_args())
