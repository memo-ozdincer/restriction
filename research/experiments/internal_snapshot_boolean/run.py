#!/usr/bin/env python3
"""Exact Boolean expression evaluation with live on-policy snapshot reuse."""
from __future__ import annotations
import argparse, hashlib, json, math, platform, time
from pathlib import Path
import numpy as np

OPS=('and','or','xor')
MODES=('fixed','independent','same','same-switch')

def expression(rng,depth,shape='full',ops=OPS):
    if depth==0:return int(rng.integers(2))
    if shape=='skew':
        dl,dr=(0,depth-1) if rng.integers(2) else (depth-1,0)
    else:dl=dr=depth-1
    return (str(rng.choice(ops)),expression(rng,dl,shape,ops),expression(rng,dr,shape,ops))

def truth(e):
    if isinstance(e,int):return e
    op,l,r=e; a,b=truth(l),truth(r)
    return int((a and b) if op=='and' else (a or b) if op=='or' else (a!=b))

def generate(rng,n,lo,hi,shape='full',ops=OPS):
    # Exact balanced answer bank; shape/depth drawn before answer-conditioned rejection.
    assert n%2==0
    ys=np.tile([0,1],n//2);rng.shuffle(ys)
    ex=[]
    for y in ys:
        d=int(rng.integers(lo,hi+1))
        while True:
            e=expression(rng,d,shape,ops)
            if truth(e)==y:break
        ex.append(e)
    return ex

def compile_expr(e,rng):
    nodes=[]; children=[]
    def walk(q):
        i=len(nodes);nodes.append(None);children.append([-1,-1])
        if isinstance(q,int):nodes[i]=q
        else:
            op,l,r=q;nodes[i]=2+OPS.index(op)
            children[i]=[walk(l),walk(r)]
        return i
    root=walk(e)
    p=rng.permutation(len(nodes)); feat=np.zeros((len(nodes),5),'f')
    child=np.full((len(nodes),2),-1,int);parent=np.full(len(nodes),-1,int)
    for i,k in enumerate(nodes):
        feat[p[i],k]=1
        for j,c in enumerate(children[i]):
            if c!=-1: child[p[i],j]=p[c];parent[p[c]]=p[i]
    # Independent bottom-up scalar evaluator of compiled tree.
    def compiled(i):
        k=int(np.argmax(feat[i]))
        if k<2:return k
        a,b=[compiled(j) for j in child[i]]
        if k==2:return a*b
        if k==3:return min(1,a+b)
        return (a+b)%2
    assert compiled(p[root])==truth(e)
    return feat,child,parent,int(p[root]),truth(e)

def make_batch(rng,n,lo,hi,shape='full',ops=OPS):
    return [compile_expr(e,rng) for e in generate(rng,n,lo,hi,shape,ops)]

def pack(bs):
    B=len(bs);N=max(len(r[0]) for r in bs)
    x=np.zeros((B,N,5),'f'); ch=np.full((B,N,2),-1,int); pa=np.full((B,N),-1,int)
    root=np.empty(B,int); y=np.empty(B,int)
    for i,(f,c,p,r,t) in enumerate(bs):
        n=len(f);x[i,:n]=f;ch[i,:n]=c;pa[i,:n]=p;root[i]=r;y[i]=t
    return x,ch,pa,root,y

def init(rng,C):
    return {'self':rng.normal(0,.3/math.sqrt(C),(C,C)).astype('f'),
            'child':rng.normal(0,.3/math.sqrt(C),(C,C)).astype('f'),
            'obs':rng.normal(0,.4,(5,C)).astype('f'),
            'bias':np.zeros(C,'f'),'out':rng.normal(0,.3/math.sqrt(C),C).astype('f'),
            'ob':np.zeros(1,'f')}

def forward(P,x,ch,root,h0,ticks,rng,sigma,cache=True):
    B,N,_=x.shape;C=len(P['out']);ix=np.arange(B)
    valid=x.sum(-1,keepdims=True)
    h=np.zeros((B,N,C),'f') if h0 is None else h0
    obs=x@P['obs']+P['bias']; records=[]
    for _ in range(ticks):
        prev=h
        near=(h[ix[:,None,None],np.maximum(ch,0)]*(ch>=0)[...,None]).sum(2)
        z=np.tanh(prev@P['self']+near@P['child']+obs)*valid
        # Consume identical RNG streams even for deterministic arm.
        noise=rng.normal(0,1,z.shape).astype('f')
        h=(z+noise*np.float32(sigma))*valid
        if cache: records.append((prev,near,z))
    logits=h[ix,root]@P['out']+P['ob'][0]
    pr=1/(1+np.exp(-np.clip(logits,-60,60)))
    return pr,h,(records,h,x,root,valid)

def backward(P,ca,ch,pa,dl,adj=None):
    records,h,x,root,valid=ca; B,N,_=x.shape;C=len(P['out']);ix=np.arange(B)
    g={k:np.zeros_like(v) for k,v in P.items()}
    g['out']=(h[ix,root]*dl[:,None]).sum(0);g['ob'][0]=dl.sum()
    dh=np.zeros_like(h);dh[ix,root]=dl[:,None]*P['out']
    if adj is not None:dh+=adj
    for prev,near,z in reversed(records):
        raw=dh*(1-z*z)*valid; flat=raw.reshape(-1,C)
        g['self']+=prev.reshape(-1,C).T@flat
        g['child']+=near.reshape(-1,C).T@flat
        g['obs']+=x.reshape(-1,5).T@flat;g['bias']+=flat.sum(0)
        back=raw@P['child'].T
        dh=raw@P['self'].T+back[ix[:,None],np.maximum(pa,0)]*(pa>=0)[...,None]
    return g,dh

def mode_at(mode,i,prefix,switch):
    if i<=prefix:return 'fixed'
    if mode=='same-switch':return 'same' if i<=switch else 'fixed'
    return mode

def train_batch(P,boards,groups,mode,action_rng,perturb_rng,select_rng,sigma):
    bs=[b for b in boards for _ in range(groups)];B=len(bs);B0=len(boards)
    x,ch,pa,root,y=pack(bs);sig=0 if mode=='fixed' else sigma
    _,h,pc=forward(P,x,ch,root,None,3,perturb_rng,sig)
    ids=np.repeat(np.arange(B0),groups)*groups+select_rng.integers(groups,size=B)
    if mode!='same':ids=np.arange(B)
    assert np.array_equal(x,x[ids]) and np.array_equal(ch,ch[ids]) and np.array_equal(root,root[ids])
    pr,_,ca=forward(P,x,ch,root,h[ids],3,perturb_rng,sig)
    actions=(action_rng.random(B)<pr).astype(int)
    rewards=(actions==y).astype('f');r=rewards.reshape(B0,groups)
    adv=(r-r.mean(1,keepdims=True)).reshape(-1)
    dl=(pr-actions)*adv/B
    g,dh=backward(P,ca,ch,pa,dl)
    donor=np.zeros_like(h);np.add.at(donor,ids,dh)
    g0,_=backward(P,pc,ch,pa,np.zeros(B,'f'),donor)
    for k in g:g[k]+=g0[k]
    counts=np.bincount(ids,minlength=B)
    return g,dict(attempts=B,wins=int(rewards.sum()),ticks=B*6,node_ticks=int(x.sum())*6,
                  mixed=int(((r.sum(1)>0)&(r.sum(1)<groups)).sum()),
                  distinct_donors=int((counts>0).sum()),reused_uses=int((counts-1).clip(0).sum()))

def update(P,m,v,g,i,lr):
    norm=math.sqrt(sum(float(np.sum(z*z)) for z in g.values()));scale=min(1.,1/max(norm,1e-12))
    for k in P:
        grad=g[k]*scale;m[k]=.9*m[k]+.1*grad;v[k]=.999*v[k]+.001*grad*grad
        P[k]-=lr*(m[k]/(1-.9**i))/(np.sqrt(v[k]/(1-.999**i))+1e-8)
    return norm

def hash_state(P,m,v,rngs):
    h=hashlib.sha256(b''.join(a.tobytes() for d in (P,m,v) for a in d.values()))
    h.update(json.dumps([r.bit_generator.state for r in rngs],sort_keys=True).encode())
    return h.hexdigest()

def evaluate(P,bs,ticks,sample_seed=123):
    probs=[];hits=0;rng=np.random.default_rng(sample_seed);noise=np.random.default_rng(987)
    for i in range(0,len(bs),32):
        x,ch,_,root,y=pack(bs[i:i+32])
        p,_,_=forward(P,x,ch,root,None,ticks,noise,0,False)
        probs.extend(np.where(y==1,p,1-p));hits+=int(((rng.random(len(y))<p)==y).sum())
    return {'wins':hits,'total':len(bs),'exact_mean_success':float(np.mean(probs))}

def run(args):
    t0=time.time(); P=init(np.random.default_rng(args.seed),args.channels)
    m={k:np.zeros_like(v) for k,v in P.items()};v={k:np.zeros_like(v) for k,v in P.items()}
    tr,ac,no,se=[np.random.default_rng(args.seed+1000*j) for j in range(1,5)]
    rngs=[tr,ac,no,se];initial=hash_state(P,m,v,rngs)
    banks={name:make_batch(np.random.default_rng(seed),args.eval_n,lo,hi,shape,ops) for name,seed,lo,hi,shape,ops in (
      ('same',90101,1,3,'full',OPS),('deeper',90102,4,5,'full',OPS),('deep',90103,6,6,'full',OPS),
      ('skew',90104,8,12,'skew',OPS),('xor_skew',90105,8,12,'skew',('xor',)),('xor_short',90106,1,3,'full',('xor',)))}
    counts={};hist=[];fhash=None;shash=None;task_hash=hashlib.sha256()
    for i in range(1,args.updates+1):
        boards=make_batch(tr,args.batch,1,3);x,ch,pa,root,y=pack(boards)
        task_hash.update(x.tobytes()+ch.tobytes()+root.tobytes()+y.tobytes())
        g,c=train_batch(P,boards,args.groups,mode_at(args.mode,i,args.prefix,args.switch),ac,no,se,args.sigma)
        norm=update(P,m,v,g,i,args.lr)
        c['nonzero_grad']=int(norm>0)
        for k,z in c.items():counts[k]=counts.get(k,0)+z
        if i==args.prefix:fhash=hash_state(P,m,v,rngs)
        if i==args.switch:shash=hash_state(P,m,v,rngs)
        if i in (1,args.prefix,args.switch,args.updates) or i%100==0:
            hist.append(dict(update=i,counts=counts.copy(),native=evaluate(P,banks['same'][:min(64,args.eval_n)],6),
                        extrapolation=evaluate(P,banks['deeper'][:min(64,args.eval_n)],12)))
    ev={name:{str(t):evaluate(P,b,t) for t in (6,9,12,18,24)} for name,b in banks.items()}
    # Training trajectory sensitivity: cache intermediate fixed-weight states only in historical checkpoints, not training.
    result=dict(config=vars(args),initial_hash=initial,fork_hash=fhash,pre_switch_hash=shash,
      train_task_sha256=task_hash.hexdigest(),training_counts=counts,history=hist,eval=ev,
      weights={k:a.tolist() for k,a in P.items()},adam_m={k:a.tolist() for k,a in m.items()},
      adam_v={k:a.tolist() for k,a in v.items()},rng_states=[r.bit_generator.state for r in rngs],
      elapsed=time.time()-t0,platform=platform.platform(),numpy=np.__version__)
    out=Path(args.out); out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(mode=args.mode,seed=args.seed,seconds=result['elapsed'],native=ev['same']['6'],
        deeper12=ev['deeper']['12'],skew18=ev['skew']['18'])),flush=True)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--seed',type=int,required=True)
    p.add_argument('--updates',type=int,default=1200);p.add_argument('--prefix',type=int,default=300);p.add_argument('--switch',type=int,default=900)
    p.add_argument('--batch',type=int,default=32);p.add_argument('--groups',type=int,default=4);p.add_argument('--channels',type=int,default=16)
    p.add_argument('--sigma',type=float,default=.1);p.add_argument('--lr',type=float,default=.003);p.add_argument('--eval-n',type=int,default=128);p.add_argument('--out',required=True)
    a=p.parse_args();assert a.batch%2==0 and a.eval_n%2==0 and 0<a.prefix<a.switch<a.updates;run(a)
if __name__=='__main__':main()
