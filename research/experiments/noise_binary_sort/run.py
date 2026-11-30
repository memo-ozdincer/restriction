"""Exact terminal binary sorting, tied local recurrent policy."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
MODES=('fixed','noise10','noise30','logit')
SIGMA={'noise10':.1,'noise30':.3}
def tasks(rng,n,width,kind='random'):
    x=np.zeros((n,width,3),'f');x[:,0,1]=1;x[:,-1,2]=1
    bits=rng.integers(2,size=(n,width))
    if kind=='balanced':
        for i in range(n):
            bits[i]=rng.permutation([0]*(width//2)+[1]*(width-width//2))
    elif kind=='alternating':
        phase=rng.integers(2,size=(n,1));bits=(np.arange(width)[None,:]+phase)%2
    x[:,:,0]=bits;y=np.sort(bits,axis=1)
    assert all(verify(a,b) for a,b in zip(x,y))
    return x,y
def verify(x,a):
    a=np.asarray(a)
    return bool(a.shape==(len(x),) and np.all((a==0)|(a==1)) and np.all(a[1:]>=a[:-1]) and int(a.sum())==int(x[:,0].sum()))
def init(seed,c=16):
    r=np.random.default_rng(seed)
    return {**{k:r.normal(0,.3/np.sqrt(c),(c,c)).astype('f') for k in ('self','left','right')},
            'obs':r.normal(0,.4,(3,c)).astype('f'),'bias':np.zeros(c,'f'),'out':r.normal(0,.3/np.sqrt(c),c).astype('f'),'ob':np.zeros(1,'f')}
def sigmoid(x):return np.exp(-np.logaddexp(0.,-x))
def forward(w,x,ticks,noise=None,cache=False,logits_noise=None):
    h=np.zeros((*x.shape[:2],len(w['out'])),'f');bx=x@w['obs']+w['bias'];hr=[]
    for t in range(ticks):
        prev=h;l=np.zeros_like(h);r=np.zeros_like(h);l[:,1:]=h[:,:-1];r[:,:-1]=h[:,1:]
        z=np.tanh(prev@w['self']+l@w['left']+r@w['right']+bx)
        if cache:hr.append((prev,l,r,z))
        h=z if noise is None else z+noise[t]
    logits=h@w['out']+w['ob'][0]
    if logits_noise is not None:logits=logits+logits_noise
    return sigmoid(logits),logits,(hr,x,h)
def backward(w,cache,dl):
    hist,x,h=cache;C=len(w['out']);g={k:np.zeros_like(v) for k,v in w.items()}
    g['out']=h.reshape(-1,C).T@dl.reshape(-1);g['ob'][0]=dl.sum()
    dh=dl[...,None]*w['out']
    for prev,l,r,z in reversed(hist):
        raw=dh*(1-z*z);flat=raw.reshape(-1,C)
        for k,a in (('self',prev),('left',l),('right',r)):g[k]+=a.reshape(-1,C).T@flat
        g['obs']+=x.reshape(-1,3).T@flat;g['bias']+=flat.sum(0)
        dh=raw@w['self'].T;dh[:,:-1]+=raw[:,1:]@w['left'].T;dh[:,1:]+=raw[:,:-1]@w['right'].T
    return g
def batch(w,x,y,g,mode,ar,nr):
    x=np.repeat(x,g,axis=0);y=np.repeat(y,g,axis=0);B,N,_=x.shape
    eps=nr.standard_normal((6,B,N,len(w['out'])),dtype=np.float32);ln=nr.standard_normal((B,N),dtype=np.float32)
    _,a,_=forward(w,x,6);_,b,_=forward(w,x,6,.3*eps);sd=float(np.sqrt(np.mean((b-a)**2)))
    p,_,ca=forward(w,x,6,eps*SIGMA[mode] if mode in SIGMA else None,True,ln*sd if mode=='logit' else None)
    act=(ar.random(p.shape)<p).astype('i');wins=np.all(act==y,axis=1)
    assert np.array_equal(wins,[verify(a,b) for a,b in zip(x,act)])
    rr=wins.reshape(-1,g).astype('f');adv=(rr-rr.mean(1,keepdims=True)).reshape(-1)
    grad=backward(w,ca,(p-act)*adv[:,None]/B)
    return grad,{'attempts':B,'wins':int(wins.sum()),'mixed':int(np.sum((rr.sum(1)>0)&(rr.sum(1)<g))),'forward_node_ticks':18*B*N,'backward_node_ticks':6*B*N}
def update(w,m,v,g,t):
    for k in w:
        z=g[k];m[k]=.9*m[k]+.1*z;v[k]=.999*v[k]+.001*z*z
        w[k]-=.003*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
def evaluate(w,n,extended=True):
    out={}
    for width in ((5,8,16,32) if extended else (5,)):
        for kind in (('random','balanced','alternating') if extended else ('random',)):
            rng=np.random.default_rng(90000+width+1000*('random','balanced','alternating').index(kind));x,y=tasks(rng,n,width,kind);u=rng.random(y.shape)
            e={}
            for tick in ((6,12,18,32,64,128) if extended else (6,)):
                p,_,_=forward(w,x,tick);q=np.where(y,p,1-p).astype('d');sample=(u<p).astype('i');greedy=(p>.5).astype('i');wins=np.all(sample==y,axis=1)
                assert np.array_equal(wins,[verify(a,b) for a,b in zip(x,sample)])
                e[str(tick)]={'exact':float(np.prod(q,1).mean()),'sampled':int(wins.sum()),'greedy':int(np.all(greedy==y,axis=1).sum()),'bit':float(q.mean()),'n':n}
            out[f'{width}-{kind}']=e
    return out
def main(a):
    start=time.monotonic();w=init(a.seed);m={k:np.zeros_like(z) for k,z in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};r=np.random.default_rng(a.seed+1000);ar=np.random.default_rng(a.seed+2000);nr=np.random.default_rng(a.seed+3000)
    counts={k:0 for k in ('attempts','wins','mixed','forward_node_ticks','backward_node_ticks')};history=[];fork=None;tasks_hash=hashlib.sha256()
    for t in range(1,a.updates+1):
        width=int(r.integers(2,6));x,y=tasks(r,a.batch,width);tasks_hash.update(x.tobytes());tasks_hash.update(y.tobytes())
        g,z=batch(w,x,y,a.groups,'fixed' if t<=a.prefix else a.mode,ar,nr)
        for k in counts:counts[k]+=z[k]
        update(w,m,v,g,t)
        if t==a.prefix:fork=hashlib.sha256(b''.join(z.tobytes() for b in (w,m,v) for z in b.values())+json.dumps([i.bit_generator.state for i in (r,ar,nr)],sort_keys=True).encode()).hexdigest()
        if t==a.prefix or t%250==0 or t==a.updates:history.append({'update':t,'eval':evaluate(w,a.eval_n,False),'counts':counts.copy()})
    out={'config':vars(a),'eval':evaluate(w,a.eval_n,not a.qualify),'history':history,'fork_hash':fork,'task_sha256':tasks_hash.hexdigest(),'counts':counts,'weights':{k:z.tolist() for k,z in w.items()},'seconds':time.monotonic()-start}
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2));print(a.mode,a.seed,out['eval']['5-random']['6'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,default='fixed');p.add_argument('--seed',type=int,required=True);p.add_argument('--prefix',type=int,default=1000);p.add_argument('--updates',type=int,default=2000);p.add_argument('--batch',type=int,default=24);p.add_argument('--groups',type=int,default=16);p.add_argument('--eval-n',type=int,default=256);p.add_argument('--qualify',action='store_true');p.add_argument('--out',required=True);main(p.parse_args())
