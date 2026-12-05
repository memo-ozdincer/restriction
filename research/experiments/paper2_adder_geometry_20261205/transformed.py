"""Fixed-context transformed-box proof proposal, preserving affine correlation across tanh relaxation."""
from pathlib import Path
import sys,json,time,itertools
import numpy as np
from scipy.linalg import solve_discrete_lyapunov
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_hybrid_wave_20261203'))
from screen import graph,load
EPS=1e-5
RNG=np.random.default_rng(92341)
def gen(w,keys):
    # pre-wave native periodic random words (avoid source), h(t) before front; every mode has samples.
    B,L=64,64
    a=RNG.integers(4,size=(B,L));c=RNG.integers(2,size=B);carry=[]
    for j in range(L):
        carry.append(c.copy());c=(c+a[:,j]//2+a[:,j]%2)//2
    c=np.array(carry).T
    # sample actual valid history at j>=1; periodically wrap state only, do not use wrapped c.
    tags=np.stack([a//2,a%2,np.zeros_like(a),np.zeros_like(a)],axis=-1)
    ob=tags@w['obs']+w['bias'];h=np.zeros_like(ob);samples=[]
    idx={k:i for i,k in enumerate(keys)};code=np.array([[idx[((int(c[b,j-1]),int(a[b,j-1])),(int(c[b,j]),int(a[b,j])))] for j in range(1,L)] for b in range(B)])
    groups=[[] for _ in keys]
    for t in range(1,65):
        h=np.tanh(h@w['self']+np.roll(h,1,axis=1)@w['near']+ob)
        if t in (4,8,16,32,48,64):
            for k in range(len(keys)):groups[k].append(h[:,1:][code==k])
    return [np.concatenate(x) for x in groups]
def select(w,groups,kind):
    H=len(w['bias']);out=[]
    for g in groups:
        if kind=='identity':p=np.eye(H)
        elif kind=='random':p=np.linalg.qr(RNG.normal(size=(H,H)))[0].T
        elif kind=='pca':p=np.linalg.eigh(np.cov(g.T))[1].T
        else:
            # self local representative Lyapunov; average derivative at sampled actual native updates
            J=(1-np.mean(g*g,axis=0))[:,None]*w['self'].T
            rho=max(abs(np.linalg.eigvals(J)))
            if rho>=.999:p=np.eye(H)
            else:
                M=solve_discrete_lyapunov(J.T,np.eye(H));p=np.linalg.cholesky(M).T
        # bound finite condition scaling
        p=p/np.linalg.norm(p,axis=1)[:,None]
        out.append(p)
    return np.array(out)
def secant(lo,hi):
    L=np.tanh(lo);U=np.tanh(hi);span=hi-lo
    m=np.where(span>1e-12,(U-L)/np.maximum(span,1e-12),1-L*L)
    m=np.clip(m,0,1)
    # residual tanh(x)-m*x, extrema at endpoints or +/-acosh(1/sqrt(m))
    a=np.arctanh(np.sqrt(np.clip(1-m,0,1-1e-15)))
    cand=np.stack([lo,hi,np.clip(a,lo,hi),np.clip(-a,lo,hi)])
    vals=np.tanh(cand)-m*cand
    l=vals.min(0);u=vals.max(0)
    return m,(l+u)/2,(u-l)/2
def propose(w,keys,edges,basis):
    n,H=len(keys),16;Pi=basis;I=np.linalg.inv(Pi);ids,js,ts=edges.T
    S,N=w['self'].T,w['near'].T
    # prewave edge self map x=P_j^-1 z_j, predecessor map y=P_i^-1 z_i
    SX=S@I[js];NX=N@I[ids];tagoff=np.array([[a//2,a%2,0,0] for a in ts])@w['obs']+w['bias']
    pj=Pi[js];globallo=-1.00002*np.abs(Pi).sum(2);globalhi=-globallo
    def step(low,high,otherlow=None,otherhigh=None):
        oldl,oldh=(low,high) if otherlow is None else (otherlow,otherhigh)
        xc=(oldl[js]+oldh[js])/2;xr=(oldh[js]-oldl[js])/2;yc=(low[ids]+high[ids])/2;yr=(high[ids]-low[ids])/2
        def mv(A,x):return (A@x[...,None])[...,0]
        ac=mv(SX,xc)+mv(NX,yc)+tagoff
        ar=mv(abs(SX),xr)+mv(abs(NX),yr)
        m,rc,rr=secant(ac-ar,ac+ar)
        # keep cross-output correlation until transformed projection; tanh residual independent
        yc_out=mv(pj,m*ac+rc)
        rad=mv(abs(pj@(m[...,None]*SX)),xr)+mv(abs(pj@(m[...,None]*NX)),yr)+mv(abs(pj),rr+EPS)+1e-10
        lower=np.full((n,H),np.inf);upper=np.full((n,H),-np.inf)
        np.minimum.at(lower,js,yc_out-rad);np.maximum.at(upper,js,yc_out+rad)
        return np.maximum(lower,globallo),np.minimum(upper,globalhi)
    def rr(lo,hi):
        return {'max_z_width':float((hi-lo).max()),'relative_to_global_mean':float(np.mean((hi-lo)/(globalhi-globallo))),'worst_mode_ratio':float(np.max(np.mean((hi-lo)/(globalhi-globallo),axis=1)))}
    lo=hi=np.zeros((n,H));hist=[]
    for t in range(1,49):
        lo,hi=step(lo,hi);hist.append(dict(t=t,**rr(lo,hi)))
    lo-=1e-8;hi+=1e-8
    for k in range(64):
        l,h=step(lo,hi);ok=np.all(l>=lo)&np.all(h<=hi)
        if ok:break
        lo=np.maximum(np.minimum(lo,l-1e-8),globallo);hi=np.minimum(np.maximum(hi,h+1e-8),globalhi)
    return {'warmup':hist,'closed':bool(ok),'closure_sweep':k,'closure':rr(lo,hi),'basis_condition_max':float(max(np.linalg.cond(x) for x in Pi))}
if __name__=='__main__':
    _,w=load(1);keys,edges,_=graph(2);groups=gen(w,keys);out={}
    for kind in ('identity','pca','lyapunov','random'):
        basis=select(w,groups,kind);r=propose(w,keys,edges,basis);out[kind]=r;print(kind,r['warmup'][3],r['warmup'][-1],r['closed'],r['closure'],flush=True)
    (P/'transformed.json').write_text(json.dumps(out,indent=2)+'\n')
