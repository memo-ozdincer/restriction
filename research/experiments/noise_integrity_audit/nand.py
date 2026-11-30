#!/usr/bin/env python3
"""Exact terminal-only NAND expression root evaluation."""
import argparse,hashlib,json,math,time
from pathlib import Path
import numpy as np
MODES=('fixed','noise10','noise30','logit')

def topology(depth,kind):
    if kind=='full':
        N=2**(depth+1)-1;internal=(N-1)//2
        children=np.full((N,2),-1,np.int64);children[:internal]=np.stack([2*np.arange(internal)+1,2*np.arange(internal)+2],1)
    elif kind=='skew':
        N=2*depth+1;children=np.full((N,2),-1,np.int64)
        for i in range(depth):children[i]=[i+1,depth+1+i]
    else:raise ValueError(kind)
    return children

def truth(bits,children):
    values=bits.copy()
    for i in range(len(children)-1,-1,-1):
        a,b=children[i]
        if a>=0:values[:,i]=1-values[:,a]*values[:,b]
    return values[:,0]

def verify(x,children):
    vals={}
    for i in range(len(children)-1,-1,-1):
        a,b=map(int,children[i]);
        if a<0:assert x[i,0]+x[i,1]==1;vals[i]=bool(x[i,1])
        else:assert x[i,2]==1;vals[i]=not(vals[a] and vals[b])
    return int(vals[0])

def tasks(rng,n,depth,kind):
    ch=topology(depth,kind);N=len(ch);leaf=ch[:,0]<0;y=rng.integers(2,size=n);bits=np.zeros((n,N),np.int64)
    # Rejection samples uniform leaves conditional on a balanced target class.
    waiting=np.arange(n)
    while len(waiting):
        cand=rng.integers(2,size=(len(waiting),N));labels=truth(cand,ch);ok=labels==y[waiting]
        bits[waiting[ok]]=cand[ok];waiting=waiting[~ok]
    x=np.zeros((n,N,3),'f');x[:,leaf,0]=1-bits[:,leaf];x[:,leaf,1]=bits[:,leaf];x[:,~leaf,2]=1
    assert np.array_equal(y,[verify(row,ch) for row in x]);return x,y,ch

def init(rng,c):
    return {'self':rng.normal(0,.3/math.sqrt(c),(c,c)).astype('f'),'near':rng.normal(0,.3/math.sqrt(c),(c,c)).astype('f'),'obs':rng.normal(0,.4,(3,c)).astype('f'),'bias':np.zeros(c,'f'),'out':rng.normal(0,.3/math.sqrt(c),c).astype('f'),'ob':np.zeros(1,'f')}

def sigmoid(x):return np.exp(-np.logaddexp(0.,-x))

def forward(w,x,ch,ticks,noise=None,cache=False,logitnoise=None):
    B,N,_=x.shape;C=len(w['out']);h=np.zeros((B,N,C),'f');bx=x@w['obs']+w['bias'];hist=[];idx=np.flatnonzero(ch[:,0]>=0);a,b=ch[idx].T
    for t in range(ticks):
        prev=h;near=np.zeros_like(h);near[:,idx]=h[:,a]+h[:,b]
        z=np.tanh(prev@w['self']+near@w['near']+bx)
        if cache:hist.append((prev,near,z))
        h=z if noise is None else z+noise[t]
    logits=h[:,0]@w['out']+w['ob'][0]
    if logitnoise is not None:logits+=logitnoise
    return sigmoid(logits),logits,(hist,x,h[:,0],idx,a,b)

def backward(w,ca,dl):
    hist,x,last,idx,a,b=ca;C=len(w['out']);g={k:np.zeros_like(v) for k,v in w.items()};g['out']=last.T@dl;g['ob'][0]=dl.sum();dh=np.zeros((len(x),x.shape[1],C),'f');dh[:,0]=dl[:,None]*w['out']
    for prev,near,z in reversed(hist):
        raw=dh*(1-z*z);flat=raw.reshape(-1,C);g['self']+=prev.reshape(-1,C).T@flat;g['near']+=near.reshape(-1,C).T@flat;g['obs']+=x.reshape(-1,3).T@flat;g['bias']+=flat.sum(0)
        dh=raw@w['self'].T;nn=raw[:,idx]@w['near'].T;dh[:,a]+=nn;dh[:,b]+=nn
    return g

def update(w,m,v,g,t,lr):
    norm=math.sqrt(sum(float(np.sum(z*z)) for z in g.values()));scale=min(1.,1/max(norm,1e-12))
    for k in w:
        z=g[k]*scale;m[k]=.9*m[k]+.1*z;v[k]=.999*v[k]+.001*z*z;w[k]-=lr*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
    return norm

def batch(w,x,y,ch,groups,mode,ar,pr):
    B=len(x)*groups;x=np.repeat(x,groups,0);y=np.repeat(y,groups);C=len(w['out']);eps=pr.standard_normal((6,B,x.shape[1],C),dtype='f');u=pr.standard_normal(B,dtype='f')
    _,clean,_=forward(w,x,ch,6);_,pert,_=forward(w,x,ch,6,.3*eps);scale=float(np.sqrt(np.mean((pert-clean)**2)))
    p,_,ca=forward(w,x,ch,6,eps*float({'noise10':.1,'noise30':.3}[mode]) if mode in ('noise10','noise30') else None,True,u*scale if mode=='logit' else None)
    a=(ar.random(B)<p).astype('f');r=(a==y).astype('f').reshape(-1,groups);adv=(r-r.mean(1,keepdims=True)).reshape(-1);g=backward(w,ca,(p-a)*adv/B)
    return g,dict(wins=int(r.sum()),attempts=B,mixed=int(np.sum((r.sum(1)>0)&(r.sum(1)<groups))),forward_node_ticks=18*B*x.shape[1],backward_node_ticks=6*B*x.shape[1])

def evaluate(w,depth,kind,ticks,n,seed):
    x,y,ch=tasks(np.random.default_rng(seed),n,depth,kind);u=np.random.default_rng(seed+123456).random(n);out={}
    for t in ticks:
        ps=[]
        for i in range(0,n,32):ps.append(forward(w,x[i:i+32],ch,t)[0])
        p=np.concatenate(ps);out[str(t)]={'exact':float(np.where(y,p,1-p).mean()),'sampled':int(((u<p)==y).sum()),'greedy':int(((p>.5)==y).sum()),'n':n}
    return out

def digest(w,m,v):return hashlib.sha256(b''.join(z.tobytes() for a in (w,m,v) for z in a.values())).hexdigest()

def run(a):
    t0=time.time();tr,ar,pr=[np.random.default_rng(a.seed+j) for j in (10000,20000,30000)];w=init(np.random.default_rng(a.seed),a.channels);m={k:np.zeros_like(z) for k,z in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};init_hash=digest(w,m,v);fork=None;hist=[];counts={k:0 for k in ('wins','attempts','mixed','forward_node_ticks','backward_node_ticks')}
    for i in range(1,a.updates+1):
        depth=int(tr.integers(1,min(3,1+(i-1)//300)+1));x,y,ch=tasks(tr,a.batch,depth,'full');g,c=batch(w,x,y,ch,a.groups,'fixed' if i<=a.prefix else a.mode,ar,pr);update(w,m,v,g,i,a.lr)
        for k in counts:counts[k]+=c[k]
        if i==a.prefix:fork=digest(w,m,v)
        if i%200==0 or i==a.updates or i==a.prefix:hist.append(dict(update=i,D3=evaluate(w,3,'full',[6],a.eval_n,90101)['6'],counts=dict(counts)))
    ev={}
    for kind,depths in [('full',(1,2,3,4,5,6,8)),('skew',(3,8,16,32))]:
        for depth in depths:ev[f'{kind}-{depth}']=evaluate(w,depth,kind,sorted(set((6,depth+1,2*depth+2))),a.eval_n,90000+depth+1000*int(kind=='skew'))
    d=dict(mode=a.mode,seed=a.seed,config=vars(a),initial_hash=init_hash,fork_hash=fork,history=hist,counts=counts,eval=ev,weights={k:z.tolist() for k,z in w.items()},seconds=time.time()-t0)
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2)+'\n');print(a.mode,a.seed,round(d['seconds'],2),{k:round(t[str(max(6,2*int(k.split('-')[1])+2))]['exact'],3) for k,t in ev.items()},flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--updates',type=int,default=3000);p.add_argument('--prefix',type=int,default=1800);p.add_argument('--batch',type=int,default=24);p.add_argument('--groups',type=int,default=8);p.add_argument('--channels',type=int,default=16);p.add_argument('--lr',type=float,default=.003);p.add_argument('--eval-n',type=int,default=128);p.add_argument('--out',required=True);run(p.parse_args())
