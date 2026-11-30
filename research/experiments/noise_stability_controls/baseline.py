import argparse,hashlib,json,math,time
from pathlib import Path
import numpy as np
CARD=(2,3,4,8,16,32)
MODES=('rl','rl_noise','ce','ce_noise')
def table(i):
    C=CARD[i//18];j=i%18;rng=np.random.default_rng(710000+i);t=rng.integers(C,size=(C,C))
    if j<5:family='iid'
    elif j<10:family='comm';t=np.triu(t)+np.triu(t,1).T
    elif j<15:family='idem';t=np.triu(t)+np.triu(t,1).T;np.fill_diagonal(t,np.arange(C))
    else:
        family=('add','multiply','min')[j-15];a=np.arange(C);t=(a[:,None]+a)%C if family=='add' else (a[:,None]*a)%C if family=='multiply' else np.minimum(a[:,None],a)
    return t.astype(int),family
def props(t):
    C=len(t);a,b,c=np.indices((C,C,C));p=np.bincount(t.ravel(),minlength=C)/C**2
    return dict(cardinality=C,commutative=bool(np.array_equal(t,t.T)),associativity=float(np.mean(t[t[a,b],c]==t[a,t[b,c]])),idempotence=float(np.mean(t.diagonal()==np.arange(C))),output_entropy=float(-sum(q*math.log2(q) for q in p if q)),identity=[i for i in range(C) if np.array_equal(t[i],np.arange(C)) and np.array_equal(t[:,i],np.arange(C))],sha256=hashlib.sha256(t.tobytes()).hexdigest())
def tree(D=None,L=None,rng=None):
    nodes=[]
    def build(d,n):
        i=len(nodes);nodes.append((-1,-1))
        if (d is not None and d>0) or (n is not None and n>1):
            if n is None:a=build(d-1,None);b=build(d-1,None)
            else:s=int(rng.integers(1,n));a=build(None,s);b=build(None,n-s)
            nodes[i]=(a,b)
        return i
    build(D,L);return np.array(nodes)
def depth(ch):
    z=np.zeros(len(ch),int)
    for i in range(len(ch)-1,-1,-1):
        a,b=ch[i]
        if a>=0:z[i]=1+max(z[a],z[b])
    return int(z[0])
def dag(rng,D):
    widths=[1]+[16]*D;starts=np.cumsum([0]+widths);ch=np.full((starts[-1],2),-1,int)
    for l in range(D):
        for i in range(starts[l],starts[l+1]):ch[i]=rng.choice(np.arange(starts[l+1],starts[l+2]),2,replace=False)
    return ch
def tasks(t,rng,n,ch,verify=False):
    C=len(t);leaf=ch[:,0]<0;v=rng.integers(C,size=(n,len(ch)));x=np.zeros((n,len(ch),C+1),'f');x[:,leaf,:C]=np.eye(C,dtype='f')[v[:,leaf]];x[:,~leaf,C]=1
    for i in range(len(ch)-1,-1,-1):
        a,b=ch[i]
        if a>=0:v[:,i]=t[v[:,a],v[:,b]]
    y=v[:,0].copy()
    if verify:
        import functools
        for j in range(n):
            @functools.lru_cache(None)
            def visit(i):
                a,b=ch[i];return int(x[j,i,:C].argmax()) if a<0 else int(t[visit(int(a)),visit(int(b))])
            assert y[j]==visit(0)
    return x,y
def init(t,rng,H):
    C=len(t);w={'self':rng.normal(0,.3/math.sqrt(H),(H,H)).astype('f'),'left':rng.normal(0,.3/math.sqrt(H),(H,H)).astype('f'),'obs':rng.normal(0,.4,(C+1,H)).astype('f'),'bias':np.zeros(H,'f'),'out':rng.normal(0,.3/math.sqrt(H),(H,C)).astype('f'),'ob':np.zeros(C,'f')}
    if not np.array_equal(t,t.T):w['right']=rng.normal(0,.3/math.sqrt(H),(H,H)).astype('f')
    return w
def forward(w,x,ch,T,noise=None,cache=False):
    B,N,_=x.shape;H=len(w['bias']);h=np.zeros((B,N,H),'f');bx=x@w['obs']+w['bias'];idx=np.flatnonzero(ch[:,0]>=0);a,b=ch[idx].T;hist=[]
    for j in range(T):
        prev=h;l=np.zeros_like(h);l[:,idx]=h[:,a];r=np.zeros_like(h);r[:,idx]=h[:,b]
        if 'right' in w:z=np.tanh(prev@w['self']+l@w['left']+r@w['right']+bx)
        else:l+=r;z=np.tanh(prev@w['self']+l@w['left']+bx)
        if cache:hist.append((prev,l,r,z))
        h=z if noise is None else z+noise[j]
    out=h[:,0]@w['out']+w['ob'];p=np.exp(out-out.max(1,keepdims=True));p/=p.sum(1,keepdims=True)
    return p,(hist,x,h[:,0],idx,a,b)
def grad(w,ca,dl):
    hist,x,last,idx,a,b=ca;H=len(w['bias']);g={k:np.zeros_like(v) for k,v in w.items()};g['out']=last.T@dl;g['ob']=dl.sum(0);dh=np.zeros((len(x),x.shape[1],H),'f');dh[:,0]=dl@w['out'].T
    for prev,l,r,z in reversed(hist):
        raw=dh*(1-z*z);f=raw.reshape(-1,H);g['self']+=prev.reshape(-1,H).T@f;g['left']+=l.reshape(-1,H).T@f;g['obs']+=x.reshape(-1,x.shape[-1]).T@f;g['bias']+=f.sum(0);dh=raw@w['self'].T
        q=raw[:,idx]@w['left'].T;dh[:,a]+=q
        if 'right' in w:g['right']+=r.reshape(-1,H).T@f;dh[:,b]+=raw[:,idx]@w['right'].T
        else:dh[:,b]+=q
    return g
def step(w,m,v,g,t,lr=.003):
    norm=math.sqrt(sum(float(np.sum(z*z)) for z in g.values()));s=min(1,1/max(norm,1e-12))
    for k in w:
        z=g[k]*s;m[k]=.9*m[k]+.1*z;v[k]=.999*v[k]+.001*z*z;w[k]-=lr*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
def digest(w,m,v):return hashlib.sha256(b''.join(z.tobytes() for a in (w,m,v) for z in a.values())).hexdigest()
def evaluate(t,w,kind,size,n,seed):
    rng=np.random.default_rng(seed);pp=[];ys=[];cost=0;H=hashlib.sha256()
    for _ in range(n if kind in ('irregular','dag') else 1):
        ch=tree(D=size) if kind=='full' else tree(L=size,rng=rng) if kind=='irregular' else dag(rng,size);D=depth(ch);T=6 if kind=='full' and size==3 else 2*(D+1)
        x,y=tasks(t,rng,1 if kind!='full' else n,ch,True)
        for a in (ch,x,y):H.update(a.tobytes())
        for i in range(0,len(y),4):
            p,_=forward(w,x[i:i+4],ch,T);pp.extend(p);cost+=len(p)*len(ch)*T
        ys.extend(y)
    p=np.array(pp);y=np.array(ys);return dict(n=len(y),exact=float(p[np.arange(len(y)),y].mean()),greedy=int((p.argmax(1)==y).sum()),labels=np.bincount(y,minlength=len(t)).tolist(),node_ticks=cost,bank_sha256=H.hexdigest())
def run(a):
    start=time.time();tab,family=table(a.table);tr,ar,pr=[np.random.default_rng(a.seed+j) for j in (10000,20000,30000)];w=init(tab,np.random.default_rng(a.seed),a.width);m={k:np.zeros_like(z) for k,z in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};counts=dict(wins=0,attempts=0,mixed=0,forward_node_ticks=0,backward_node_ticks=0);initial=digest(w,m,v);fork=None
    for i in range(1,a.updates+1):
        D=int(tr.integers(1,min(3,1+(i-1)//300)+1));ch=tree(D=D);x,y=tasks(tab,tr,24,ch);x=np.repeat(x,8,0);y=np.repeat(y,8);B=len(y);eps=pr.standard_normal((6,B,len(ch),a.width),dtype='f');p,ca=forward(w,x,ch,6,.3*eps if a.mode.endswith('noise') and i>a.prefix else None,True)
        ac=(ar.random(B)[:,None]>np.cumsum(p,1)).sum(1).clip(0,p.shape[1]-1);r=(ac==y).astype('f').reshape(-1,8);adv=(r-r.mean(1,keepdims=True)).reshape(-1);dl=p.copy()
        if a.mode.startswith('ce'):dl[np.arange(B),y]-=1;dl/=B
        else:dl[np.arange(B),ac]-=1;dl*=adv[:,None]/B
        step(w,m,v,grad(w,ca,dl),i);counts['wins']+=int(r.sum());counts['attempts']+=B;counts['mixed']+=int(((r.sum(1)>0)&(r.sum(1)<8)).sum());counts['forward_node_ticks']+=6*B*len(ch);counts['backward_node_ticks']+=6*B*len(ch)
        if i==a.prefix:fork=digest(w,m,v)
    E={f'{k}-{s}':evaluate(tab,w,k,s,n,81000+s) for k,s,n in [('full',3,128),('full',5,64),('full',8,32),('full',12,8),('irregular',256,32),('dag',32,32)]}
    R=dict(config=vars(a),table=a.table,family=family,properties=props(tab),operation=tab.tolist(),initial=initial,fork=fork,counts=counts,parameters=sum(z.size for z in w.values()),eval=E,weights={k:z.tolist() for k,z in w.items()},seconds=time.time()-start)
    Path(a.out).write_text(json.dumps(R,separators=(',',':'))+'\n');print(a.table,a.seed,a.mode,a.width,round(E['full-3']['exact'],3),round(E['irregular-256']['exact'],3),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--table',type=int,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--width',type=int,default=16);p.add_argument('--updates',type=int,default=3000);p.add_argument('--prefix',type=int,default=1800);p.add_argument('--out',required=True);run(p.parse_args())
