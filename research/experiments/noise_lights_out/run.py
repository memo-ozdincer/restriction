"""Terminal-only recurrent Lights Out policy; numpy."""
import argparse, hashlib,json,time,platform
from pathlib import Path
import numpy as np
from dataclasses import dataclass

MODES=('fixed','noise','matched')
TICKS=(3,6,12,18,32)

@dataclass
class Geometry:
    rows:int
    cols:int
    nb:np.ndarray
    mask:np.ndarray
    A:np.ndarray
    null:np.ndarray

def geometry(r,c):
    n=r*c;nb=np.zeros((n,4),np.int64);mask=np.zeros((n,4),np.float32);A=np.eye(n,dtype=np.uint8)
    for j in range(n):
        a,b=divmod(j,c);adj=[i*c+k for i,k in ((a-1,b),(a+1,b),(a,b-1),(a,b+1)) if 0<=i<r and 0<=k<c]
        nb[j,:len(adj)]=adj;mask[j,:len(adj)]=1;A[j,adj]=1
    M=A.copy();piv=[];i=0
    for j in range(n):
        ks=np.flatnonzero(M[i:,j])
        if not len(ks):continue
        k=i+ks[0];M[[i,k]]=M[[k,i]]
        for k in np.flatnonzero(M[:,j]):
            if k!=i:M[k]^=M[i]
        piv.append(j);i+=1
    basis=[]
    for j in set(range(n))-set(piv):
        x=np.zeros(n,np.uint8);x[j]=1
        x[piv]=M[:len(piv),j]
        basis.append(x)
    null=np.zeros((1,n),np.uint8)
    for x in basis:null=np.concatenate([null,null^x],axis=0)
    assert not np.any((null@A)%2)
    return Geometry(r,c,nb,mask,A,null)

def scalar_verify(g,lights,press):
    x=list(map(int,lights))
    for j,p in enumerate(press):
        if p:
            a,b=divmod(j,g.cols)
            for i,k in ((a,b),(a-1,b),(a+1,b),(a,b-1),(a,b+1)):
                if 0<=i<g.rows and 0<=k<g.cols:x[i*g.cols+k]^=1
    return not any(x)

def gather(h,g):
    return (h[:,g.nb,:]*g.mask[None,:,:,None]).sum(2)

def init(rng,C):
    return dict(self=rng.normal(0,.3/np.sqrt(C),(C,C)).astype('f'),near=rng.normal(0,.3/np.sqrt(C),(C,C)).astype('f'),obs=rng.normal(0,.4,(2,C)).astype('f'),bias=np.zeros(C,'f'),out=rng.normal(0,.3/np.sqrt(C),C).astype('f'),out_bias=np.zeros(1,'f'))

def forward(P,g,lights,ticks,rng,noise=False,cache=True):
    B,N=lights.shape;C=len(P['out']);x=np.stack((np.ones_like(lights),lights),axis=-1).astype('f')
    bh=x@P['obs']+P['bias'];h=np.zeros((B,N,C),'f');rec=[]
    for _ in range(ticks):
        prev=h;near=gather(prev,g);z=np.tanh(prev@P['self']+near@P['near']+bh)
        h=z+rng.normal(0,.1,z.shape).astype('f') if noise else z
        if cache:rec.append((prev,near,z))
    logit=h@P['out']+P['out_bias'];p=(1/(1+np.exp(-np.clip(logit,-60,60)))).astype('f')
    return p,(rec,x,h,g)

def backward(P,cache,dl):
    rec,x,h,g=cache;C=len(P['out']);G={k:np.zeros_like(v) for k,v in P.items()}
    G['out']=(h*dl[:,:,None]).sum((0,1));G['out_bias'][0]=dl.sum()
    dh=dl[:,:,None]*P['out']
    for prev,near,z in reversed(rec):
        raw=dh*(1-z*z);f=raw.reshape(-1,C)
        G['self']+=prev.reshape(-1,C).T@f;G['near']+=near.reshape(-1,C).T@f
        G['obs']+=x.reshape(-1,2).T@f;G['bias']+=f.sum(0)
        dh=raw@P['self'].T+gather(raw@P['near'].T,g)
    return G

def update(P,m,v,g,i,lr):
    norm=np.sqrt(sum(float(np.sum(z*z)) for z in g.values()));scale=min(1.,1/max(norm,1e-12))
    for k in P:
        d=g[k]*scale;m[k]=.9*m[k]+.1*d;v[k]=.999*v[k]+.001*d*d
        P[k]-=lr*(m[k]/(1-.9**i))/(np.sqrt(v[k]/(1-.999**i))+1e-8)
    return norm

def batch(P,g,B,G,rng,arng,nrng,mode,ticks=6):
    witness=rng.integers(0,2,(B,g.rows*g.cols),dtype=np.uint8)
    lights=np.repeat((witness@g.A)%2,G,axis=0);N=lights.shape[1]
    c,cc=forward(P,g,lights,ticks,nrng,False)
    p,cache=forward(P,g,lights,ticks,nrng,mode!='fixed')
    if mode=='matched':cache=cc
    a=(arng.random(p.shape)<p).astype(np.uint8)
    r=~np.any((lights+a@g.A)%2,axis=1)
    for j in np.flatnonzero(r):assert scalar_verify(g,lights[j],a[j])
    # Check failures on alternating representative row; complete independent
    # verifier runs on every row in evaluation.
    assert scalar_verify(g,lights[0],a[0])==bool(r[0])
    rr=r.astype('f').reshape(B,G);adv=(rr-rr.mean(1,keepdims=True)).reshape(-1)
    grad=backward(P,cache,(p-a)*adv[:,None]/len(p))
    return grad,dict(wins=int(r.sum()),attempts=len(p),mixed=int(np.sum((rr.sum(1)>0)&(rr.sum(1)<G))),
                     ticks_forward=2*ticks*len(p)*N,ticks_backward=ticks*len(p)*N,nonzero=int(any(np.any(v) for v in grad.values())))

def evaluate(P,g,n,ticks,seed):
    rng=np.random.default_rng(seed);w=rng.integers(0,2,(n,g.rows*g.cols),dtype=np.uint8);x=(w@g.A)%2
    p,_=forward(P,g,x,ticks,rng,False,False)
    sols=w[:,None,:]^g.null[None,:,:]
    probs=np.where(sols,p[:,None,:],1.-p[:,None,:]).prod(-1,dtype=np.float64).sum(-1)
    a=(rng.random(p.shape)<p).astype(np.uint8)
    verified=np.array([scalar_verify(g,z,b) for z,b in zip(x,a)])
    assert np.array_equal(verified,~np.any((x+a@g.A)%2,axis=1))
    # For independent Bernoullis, parity expectation product of E[(-1)^a].
    parity=np.stack([np.prod(1-2*p[:,g.A[:,j].astype(bool)],axis=1) for j in range(g.A.shape[1])],axis=1)
    exp_off=((1+(1-2*x.astype('f'))*parity)/2).mean()
    return dict(exact=float(probs.mean()),wins=int(verified.sum()),n=n,expected_lamps_off=float(exp_off),
                random_baseline=len(g.null)/(2**g.A.shape[0]))

def run(a):
    start=time.time();P=init(np.random.default_rng(a.seed),a.channels);m={k:np.zeros_like(z) for k,z in P.items()};v={k:np.zeros_like(z) for k,z in P.items()}
    rng,arng,nrng=[np.random.default_rng(a.seed+i) for i in (1000,2000,3000)]
    train=[geometry(2,2),geometry(2,3)]
    tests=[geometry(r,c) for r,c in ((2,2),(2,3),(2,4),(2,5),(2,7),(3,3),(3,4),(4,4))]
    counts={};history=[];fork=None
    for i in range(1,a.updates+1):
        g=train[(i-1)%2];effective='fixed' if i<=a.prefix else a.mode
        grad,c=batch(P,g,a.batch,a.groups,rng,arng,nrng,effective)
        update(P,m,v,grad,i,a.lr)
        for k,z in c.items():counts[k]=counts.get(k,0)+z
        if i==a.prefix:fork=hashlib.sha256(b''.join(z.tobytes() for d in (P,m,v) for z in d.values())+json.dumps([r.bit_generator.state for r in (rng,arng,nrng)],sort_keys=True).encode()).hexdigest()
        if i in (a.prefix,a.updates) or i%200==0:
            history.append(dict(update=i,counts=counts.copy(),scores={f'{g.rows}x{g.cols}':evaluate(P,g,128,6,81000+j) for j,g in enumerate(train)}))
    per_board_nodes=sum(train[(i-1)%2].rows*train[(i-1)%2].cols for i in range(1,a.updates+1))
    assert counts['ticks_forward']==2*6*a.batch*a.groups*per_board_nodes and counts['ticks_backward']==6*a.batch*a.groups*per_board_nodes
    results={f'{g.rows}x{g.cols}':{str(t):evaluate(P,g,a.eval_n,t,82000+j) for t in TICKS} for j,g in enumerate(tests)}
    out=dict(config=vars(a),fork_hash=fork,counts=counts,history=history,eval=results,weights={k:z.tolist() for k,z in P.items()},elapsed=time.time()-start,numpy=np.__version__,platform=platform.platform())
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2))
    print(a.mode,a.seed,round(out['elapsed'],1),{k:round(v['6']['exact'],3) for k,v in results.items()},flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--seed',type=int,default=42);p.add_argument('--updates',type=int,default=2000);p.add_argument('--prefix',type=int,default=100)
    p.add_argument('--batch',type=int,default=24);p.add_argument('--groups',type=int,default=16);p.add_argument('--channels',type=int,default=12);p.add_argument('--lr',type=float,default=.003);p.add_argument('--eval-n',type=int,default=256);p.add_argument('--out',required=True)
    a=p.parse_args();run(a)
