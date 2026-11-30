import argparse,hashlib,json,math,time
from pathlib import Path
import numpy as np
DOMAINS={'reach':2,'nearest':3,'distance3':3}
def graph(rng,n,kind,domain):
    a=np.zeros((n,n),'f')
    def edge(i,j):a[i,j]=a[j,i]=1
    ends=[(0,n//2),(n//2,n)] if domain=='reach' else [(0,n)]
    for lo,hi in ends:
        for i in range(lo+1,hi):
            edge(i,i-1 if kind=='path' else int(rng.integers(lo,i)))
        if kind=='random':
            for _ in range((hi-lo)//2):
                i,j=rng.integers(lo,hi,2)
                if i!=j:edge(i,j)
    # permute all but query 0, preventing index shortcuts.
    perm=np.r_[0,rng.permutation(np.arange(1,n))];return a[perm][:,perm]
def bfs(a):
    n=len(a);dist=np.full(n,n+1);dist[0]=0;q=[0]
    for i in q:
        for j in np.flatnonzero(a[i]):
            if dist[j]>n:dist[j]=dist[i]+1;q.append(j)
    return dist
def make(d,rng,n,kind,batch,training=False):
    C=DOMAINS[d]
    while True:
        A=graph(rng,n,kind,d);di=bfs(A)
        if training and max(di[di<=n])>5:continue
        if d=='reach':choices=[np.flatnonzero(di>n),np.flatnonzero(di<=n)]
        elif d=='distance3':choices=[np.flatnonzero(di%3==c) for c in range(3)]
        else:
            pairs=np.array([(i,j) for i in range(n) for j in range(n)])
            v=np.sign(di[pairs[:,0]]-di[pairs[:,1]])+1;choices=[pairs[v==c] for c in range(3)]
        if all(len(q) for q in choices):break
        if kind=='path' and d=='nearest':
            # Path rooted at endpoint has no ties; allow both markers at same node.
            choices[1]=np.array([(i,i) for i in range(n)]);break
    y=rng.integers(C,size=batch);x=np.zeros((batch,n,3),'f');x[:,0,0]=1
    for i,c in enumerate(y):
        q=choices[c][rng.integers(len(choices[c]))]
        if d=='nearest':x[i,q[0],1]=1;x[i,q[1],2]=1
        else:x[i,q,1]=1
    # Independent Bellman-Ford-style closure, no training labels beyond root.
    dist=np.full(n,n+1);dist[0]=0
    for _ in range(n):
        nd=np.minimum(dist, np.min(np.where(A>0,dist[None,:]+1,n+1),1))
        if np.array_equal(nd,dist):break
        dist=nd
    assert np.array_equal(dist,di)
    z=[]
    for row in x:
        i=int(row[:,1].argmax())
        z.append(int(dist[i]<=n) if d=='reach' else int(dist[i]%3) if d=='distance3' else int(np.sign(dist[i]-dist[int(row[:,2].argmax())])+1))
    assert np.array_equal(y,z)
    return x,y,A,int(max(di[di<=n]))
def init(rng,C,H=16):
    return {'self':rng.normal(0,.3/math.sqrt(H),(H,H)).astype('f'),'near':rng.normal(0,.3/math.sqrt(H),(H,H)).astype('f'),'obs':rng.normal(0,.4,(3,H)).astype('f'),'bias':np.zeros(H,'f'),'out':rng.normal(0,.3/math.sqrt(H),(H,C)).astype('f'),'ob':np.zeros(C,'f')}
def forward(w,x,A,T,noise=None,cache=False):
    B,N,_=x.shape;H=len(w['bias']);h=np.zeros((B,N,H),'f');bx=x@w['obs']+w['bias'];hist=[]
    # Sparse neighbor gather for large graphs.
    if N>16:
        deg=A.sum(1).astype(int);idx=np.zeros((N,max(deg)),int);mask=np.zeros_like(idx,dtype='f')
        for i,row in enumerate(A):
            j=np.flatnonzero(row);idx[i,:len(j)]=j;mask[i,:len(j)]=1
        def aggregate(h):return (h[:,idx]*mask[None,:,:,None]).sum(2)
    else:
        def aggregate(h):return A@h
    for t in range(T):
        prev=h;near=aggregate(h);z=np.tanh(h@w['self']+near@w['near']+bx)
        if cache:hist.append((prev,near,z))
        h=z if noise is None else z+noise[t]
    logits=h[:,0]@w['out']+w['ob'];p=np.exp(logits-logits.max(1,keepdims=True));p/=p.sum(1,keepdims=True)
    return p,(hist,x,h[:,0],A)
def grad(w,ca,dl):
    hist,x,last,A=ca;H=len(w['bias']);g={k:np.zeros_like(v) for k,v in w.items()};g['out']=last.T@dl;g['ob']=dl.sum(0);dh=np.zeros((len(x),x.shape[1],H),'f');dh[:,0]=dl@w['out'].T
    for prev,near,z in reversed(hist):
        raw=dh*(1-z*z);f=raw.reshape(-1,H);g['self']+=prev.reshape(-1,H).T@f;g['near']+=near.reshape(-1,H).T@f;g['obs']+=x.reshape(-1,3).T@f;g['bias']+=f.sum(0);dh=raw@w['self'].T+A.T@(raw@w['near'].T)
    return g
def update(w,m,v,g,t):
    norm=math.sqrt(sum(float(np.sum(z*z)) for z in g.values()));s=min(1,1/max(norm,1e-12))
    for k in w:
        z=g[k]*s;m[k]=.9*m[k]+.1*z;v[k]=.999*v[k]+.001*z*z;w[k]-=.003*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
def ev(d,w,n,kind,seed):
    rng=np.random.default_rng(seed);pp=[];yy=[];uu=[];cost=0
    for _ in range(8):
        x,y,A,D=make(d,rng,n,kind,16,training=n<=8);T=max(6,2*D+2) if n>8 else 6
        p,_=forward(w,x,A,T);pp.extend(p);yy.extend(y);uu.extend(rng.random(len(y)));cost+=len(y)*n*T
    p=np.array(pp);y=np.array(yy);a=(np.array(uu)[:,None]>np.cumsum(p,1)).sum(1).clip(0,p.shape[1]-1)
    return dict(n=len(y),exact=float(p[np.arange(len(y)),y].mean()),greedy=int((p.argmax(1)==y).sum()),sampled=int((a==y).sum()),labels=np.bincount(y,minlength=p.shape[1]).tolist(),node_ticks=cost)
def run(a):
    start=time.time();d=a.domain;seed=a.seed;tr,ar,pr=[np.random.default_rng(seed+i) for i in (10000,20000,30000)];w=init(np.random.default_rng(seed),DOMAINS[d]);m={k:np.zeros_like(z) for k,z in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};counts=dict(wins=0,attempts=0,mixed=0,forward_node_ticks=0,backward_node_ticks=0)
    for t in range(1,3001):
        n=int(tr.integers(5,9));x,y,A,_=make(d,tr,n,'random',24,True);x=np.repeat(x,8,0);y=np.repeat(y,8);B=len(y);eps=pr.standard_normal((6,B,n,16),dtype='f');p,ca=forward(w,x,A,6,.3*eps if a.mode=='noise30' and t>1800 else None,True)
        ac=(ar.random(B)[:,None]>np.cumsum(p,1)).sum(1).clip(0,p.shape[1]-1);r=(ac==y).astype('f').reshape(-1,8);adv=(r-r.mean(1,keepdims=True)).reshape(-1);dl=p.copy();dl[np.arange(B),ac]-=1;dl*=adv[:,None]/B;update(w,m,v,grad(w,ca,dl),t)
        counts['wins']+=int(r.sum());counts['attempts']+=B;counts['mixed']+=int(((r.sum(1)>0)&(r.sum(1)<8)).sum());counts['forward_node_ticks']+=6*B*n;counts['backward_node_ticks']+=6*B*n
        if t==1800:
            fork=hashlib.sha256(b''.join(z.tobytes() for a in (w,m,v) for z in a.values())).hexdigest();print(d,seed,a.mode,'fork',ev(d,w,8,'random',90101),flush=True)
    E={f'{kind}-{n}':ev(d,w,n,kind,90600+n) for kind,n in [('random',8),('random',32),('random',128),('path',32),('path',128)]}
    R=dict(domain=d,seed=seed,mode=a.mode,fork=fork,counts=counts,eval=E,weights={k:z.tolist() for k,z in w.items()},seconds=time.time()-start)
    Path(a.out).write_text(json.dumps(R,indent=2)+'\n');print(d,seed,a.mode,{k:round(v['exact'],3) for k,v in E.items()},flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--domain',choices=DOMAINS,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--mode',choices=['fixed','noise30'],required=True);p.add_argument('--out',required=True);run(p.parse_args())
