import argparse,hashlib,json,time,math
from pathlib import Path
import numpy as np
def graph(rng,n,kind):
    if kind=='cubic':
        for trial in range(10000):
            z=rng.permutation(np.repeat(np.arange(n),3)).reshape(-1,2)
            if np.any(z[:,0]==z[:,1]):continue
            e=np.sort(z,1)
            if len(np.unique(e,axis=0))!=len(e):continue
            break
        else:raise RuntimeError('configuration rejection')
    elif kind=='bipartite':
        for trial in range(10000):
            a=np.tile(np.arange(n//2),3)
            b=np.concatenate([rng.permutation(n//2)+n//2 for _ in range(3)])
            e=np.stack([a,b],1)
            if len(np.unique(e,axis=0))==len(e):break
        else:raise RuntimeError('bipartite rejection')
        p=rng.permutation(n);e=np.sort(p[e],1)
    elif kind=='er':
        a,b=np.triu_indices(n,1);ok=rng.random(len(a))<3/(n-1);e=np.stack([a[ok],b[ok]],1)
    else:raise ValueError(kind)
    A=np.zeros((n,n),'f')
    A[e[:,0],e[:,1]]=A[e[:,1],e[:,0]]=1
    assert not np.any(A.diagonal()) and np.array_equal(A,A.T)
    return A,e
def obs(rng,A,k):
    n=len(A);x=np.empty((k,n,2),'f')
    x[:,:,0]=rng.standard_normal((k,n),dtype='f')
    x[:,:,1]=A.sum(1)/3
    return x
def verify(actions,edges,objective):
    actions=np.asarray(actions)
    assert actions.ndim==2 and np.all((actions==0)|(actions==1))
    a,b=edges.T
    if objective=='cut':
        v=(actions[:,a]!=actions[:,b]).sum(1)
        return v.astype('f')/max(1,len(edges)),np.ones(len(actions),bool),v
    valid=~np.any((actions[:,a]==1)&(actions[:,b]==1),axis=1)
    v=actions.sum(1)
    return (v*valid).astype('f')/actions.shape[1],valid,v
def reward_fast(a,A,objective):
    # Independent matrix-based terminal oracle in training; compare with edge oracle.
    if objective=='cut':
        cuts=np.einsum('bi,bij,bj->b',a,A,1-a)
        return cuts/np.maximum(1,A.sum((1,2))/2)
    bad=np.einsum('bi,bij,bj->b',a,A,a)
    return a.mean(1)*(bad==0)
def init(rng,H=16):
    return dict(self=rng.normal(0,.3/math.sqrt(H),(H,H)).astype('f'),near=rng.normal(0,.3/math.sqrt(H),(H,H)).astype('f'),obs=rng.normal(0,.4,(2,H)).astype('f'),bias=np.zeros(H,'f'),out=rng.normal(0,.3/math.sqrt(H),H).astype('f'),ob=np.zeros(1,'f'))
def sigmoid(z):return np.exp(-np.logaddexp(0.,-z))
def forward(w,x,M,T,noise=None,cache=False):
    h=np.zeros((*x.shape[:2],len(w['bias'])),'f');bx=x@w['obs']+w['bias'];hist=[]
    for t in range(T):
        prev=h;near=M@h;z=np.tanh(h@w['self']+near@w['near']+bx)
        if cache:hist.append((prev,near,z))
        h=z if noise is None else z+noise[t]
    p=sigmoid(h@w['out']+w['ob'][0])
    return p,(hist,x,h,M)
def backward(w,ca,dl):
    hist,x,last,M=ca;H=len(w['bias']);g={k:np.zeros_like(z) for k,z in w.items()}
    g['out']=last.reshape(-1,H).T@dl.ravel();g['ob'][0]=dl.sum();dh=dl[...,None]*w['out']
    for prev,near,z in reversed(hist):
        raw=dh*(1-z*z);f=raw.reshape(-1,H)
        g['self']+=prev.reshape(-1,H).T@f;g['near']+=near.reshape(-1,H).T@f;g['obs']+=x.reshape(-1,2).T@f;g['bias']+=f.sum(0)
        dh=raw@w['self'].T+np.swapaxes(M,-1,-2)@(raw@w['near'].T)
    return g
def update(w,m,v,g,t):
    norm=math.sqrt(sum(float(np.sum(z*z)) for z in g.values()));s=min(1,1/max(norm,1e-12))
    for k in w:
        z=g[k]*s;m[k]=.9*m[k]+.1*z;v[k]=.999*v[k]+.001*z*z;w[k]-=.003*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
def make_train(rng,n,B,groups):
    G=[graph(rng,n,'cubic') for _ in range(B)]
    x=np.stack([obs(rng,A,1)[0] for A,e in G]);A=np.stack([A for A,e in G])
    A=np.repeat(A,groups,0);x=np.repeat(x,groups,0)
    M=A/np.maximum(1,A.sum(2,keepdims=True))
    return x,A,M,G
def evaluate(w,bank,objective):
    out={}
    for key,items in bank.items():
        rows=[]
        for A,e,x,u,ref in items:
            M=A/np.maximum(1,A.sum(1,keepdims=True))
            t=0;h=np.zeros((*x.shape[:2],len(w['bias'])),'f');bx=x@w['obs']+w['bias'];row={}
            for tick in range(1,25):
                h=np.tanh(h@w['self']+(M@h)@w['near']+bx)
                if tick not in (6,12,24):continue
                p=sigmoid(h@w['out']+w['ob'][0])
                for kind,a in [('greedy',(p>.5).astype('f')),('sample',(u<p).astype('f'))]:
                    q,valid,size=verify(a,e,objective)
                    row[f'{tick}-{kind}']=dict(mean=float(q.mean()),best=float(q.max()),valid=int(valid.sum()),n=len(q),size=float(size[valid].mean()/len(A)) if valid.any() else None,raw=[float(v) for v in q],valid_raw=valid.tolist())
            rows.append(dict(score=row,ref=ref))
        out[key]=rows
    return out
def exact(A,e):
    n=len(A);bestc=0;besti=0
    for s in range(0,2**n,8192):
        v=(np.arange(s,min(s+8192,2**n),dtype='uint32')[:,None]>>np.arange(n))&1
        a,b=e.T
        bestc=max(bestc,int((v[:,a]!=v[:,b]).sum(1).max()))
        valid=~np.any((v[:,a]==1)&(v[:,b]==1),1)
        if valid.any():besti=max(besti,int(v[valid].sum(1).max()))
    return bestc,besti
def cut_flip(A,x):
    y=x.copy().astype(int);n=len(A)
    for _ in range(n*n):
        # gain = same neighbors minus differing neighbors
        s=2*y-1;gain=s*(A@s);i=int(np.argmax(gain))
        if gain[i]<=0:break
        y[i]^=1
    assert np.max((2*y-1)*(A@(2*y-1)))<=0
    return y
def mis_greedy(A,priority,degree=False):
    n=len(A);alive=np.ones(n,bool);s=np.zeros(n,int)
    while alive.any():
        ix=np.flatnonzero(alive)
        if degree:
            d=A[ix][:,ix].sum(1);ix=ix[d==d.min()]
        i=int(ix[np.argmax(priority[ix])]);s[i]=1;alive[i]=False;alive[A[i]>0]=False
    assert not np.any((s[:,None]*s[None,:])*A)
    return s
def refs(A,e,x,opt):
    n=len(A);m=len(e);random=(x[:,:,0]>0).astype(int)
    L=np.diag(A.sum(1))-A;val,vec=np.linalg.eigh(L)
    spectral=(vec[:,-1]>0).astype(int);sg=cut_flip(A,spectral)
    cuts={'random':random,'flip':np.stack([cut_flip(A,r) for r in random]),'spectral':spectral[None,:],'spectral_flip':sg[None,:]}
    # maximal matching gives valid independent-set upper bound
    free=np.ones(n,bool);matches=0
    for a,b in e:
        if free[a] and free[b]:free[a]=free[b]=False;matches+=1
    mis={'random':random,'priority':np.stack([mis_greedy(A,r[:,0]) for r in x]),'min_degree':np.stack([mis_greedy(A,r[:,0],True) for r in x])}
    out={}
    for obj,modes,upper in [('cut',cuts,min(m,float(val[-1])*n/4) if m else 0),('mis',mis,n-matches)]:
        ref={}
        for k,v in modes.items():
            q,ok,s=verify(v,e,obj);ref[k]=dict(mean=float(q.mean()),best=float(q.max()),valid=int(ok.sum()),n=len(ok))
        ref['upper']=float(upper/(max(1,m) if obj=='cut' else n))
        ref['opt']=None if opt is None else float(opt[0]/max(1,m) if obj=='cut' else opt[1]/n)
        out[obj]=ref
    return out
def bank_build(path):
    rng=np.random.default_rng(985011);records=[]
    for kind,n in [('cubic',16),('cubic',20),('cubic',32),('cubic',64),('cubic',128),('cubic',256),('bipartite',32),('bipartite',128),('er',32),('er',128)]:
        for j in range(16):
            A,e=graph(rng,n,kind);x=obs(rng,A,8);u=rng.random((8,n));opt=exact(A,e) if n<=20 else (len(e),n//2) if kind=='bipartite' else None
            ref=refs(A,e,x,opt)
            records.append(dict(kind=kind,n=n,edges=e.tolist(),x=x.tolist(),u=u.tolist(),ref=ref))
    Path(path).write_text(json.dumps(records,separators=(',',':'))+'\n');print('bank built',len(records),flush=True)
def bank_load(path,objective):
    out={}
    for r in json.loads(Path(path).read_text()):
        n=r['n'];e=np.array(r['edges'],int).reshape(-1,2);A=np.zeros((n,n),'f');A[e[:,0],e[:,1]]=A[e[:,1],e[:,0]]=1
        out.setdefault(f'{r["kind"]}-{n}',[]).append((A,e,np.array(r['x'],'f'),np.array(r['u']),r['ref'][objective]))
    return out
def train(a):
    tr,ar,pr=[np.random.default_rng(a.seed+j) for j in (10000,20000,30000)];w=init(np.random.default_rng(a.seed));m={k:np.zeros_like(z) for k,z in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};digest=lambda:hashlib.sha256(b''.join(z.tobytes() for d in (w,m,v) for z in d.values())).hexdigest()
    cnt=dict(attempts=0,valid=0,reward_sum=0.,mixed=0,node_ticks=0);hash_=hashlib.sha256();checkpoint=None;hist=[];t0=time.time()
    for t in range(1,3001):
        n=int(tr.choice((8,12,16,20)));x,A,M,G=make_train(tr,n,24,8);B=len(x);eps=.3*pr.standard_normal((6,B,n,16),dtype='f')
        hash_.update(x.tobytes());hash_.update(A.tobytes())
        p,ca=forward(w,x,M,6,eps if a.mode=='noise30' and t>1800 else None,True);acts=(ar.random(p.shape)<p).astype('f')
        y=reward_fast(acts,A,a.objective);ref=[];valid=0
        for j,(_,e) in enumerate(G):
            q,z,_=verify(acts[8*j:8*j+8],e,a.objective);ref.extend(q);valid+=int(z.sum())
        assert np.allclose(y,ref,rtol=1e-6,atol=1e-7)
        r=y.reshape(-1,8);adv=(r-r.mean(1,keepdims=True)).ravel();g=backward(w,ca,(p-acts)*adv[:,None]/B);update(w,m,v,g,t)
        cnt['attempts']+=B;cnt['valid']+=valid;cnt['reward_sum']+=float(y.sum());cnt['mixed']+=int((r.max(1)>r.min(1)).sum());cnt['node_ticks']+=2*6*B*n
        if t==1800:checkpoint=digest()
        if t in (600,1200,1800,2400,3000):hist.append(dict(update=t,counts=dict(cnt)))
    bank=bank_load(a.bank,a.objective);ev=evaluate(w,bank,a.objective)
    R=dict(seed=a.seed,objective=a.objective,mode=a.mode,fork=checkpoint,initial_seed=a.seed,params=sum(z.size for z in w.values()),counts=cnt,history=hist,task_sha256=hash_.hexdigest(),bank_sha256=hashlib.sha256(Path(a.bank).read_bytes()).hexdigest(),weights={k:z.tolist() for k,z in w.items()},eval=ev,seconds=time.time()-t0)
    Path(a.out).write_text(json.dumps(R,separators=(',',':'))+'\n');print(a.objective,a.seed,a.mode,round(R['seconds'],1),[(k,round(np.mean([r['score']['12-greedy']['mean'] for r in v]),4)) for k,v in ev.items()],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build-bank');p.add_argument('--objective',choices=['cut','mis']);p.add_argument('--seed',type=int);p.add_argument('--mode',choices=['fixed','noise30']);p.add_argument('--bank',default='bank.json');p.add_argument('--out');a=p.parse_args()
 if a.build_bank:bank_build(a.build_bank)
 else:train(a)
