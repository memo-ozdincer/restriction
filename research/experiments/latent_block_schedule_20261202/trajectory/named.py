import argparse, hashlib, json, math, time
from pathlib import Path
import numpy as np
DOMAINS={'minmax5':(5,2,False),'sets':(4,2,False),'tropical':(4,2,False),'rps':(3,1,False),'sum3':(3,1,False),'mixed':(2,3,False),'implication':(2,1,True),'mod3':(3,2,False),'mul5':(5,1,False),'compare':(3,1,True),'functions':(4,1,True),'minimax':(3,2,False)}
DOMAINS.update({'nand':(2,1,False),'minmax8':(8,2,False),'minmax16':(16,2,False),'setext':(4,5,True),'setext16':(16,5,True),'relation':(16,3,True)})
DOMAINS={k:DOMAINS[k] for k in ('nand','minimax','minmax5','minmax8','minmax16','sets','tropical','rps','setext','setext16','relation')}
DOMAINS['minrps']=(3,2,False)
def op(d,k,a,b):
    if d=='minrps':return np.where(k==0,np.minimum(a,b),np.where((a-b)%3==1,a,b))
    if d=='nand':return 1-a*b
    if d in ('setext','setext16'):
        mask=DOMAINS[d][0]-1
        return np.where(k==0,a&b,np.where(k==1,a|b,np.where(k==2,a^b,np.where(k==3,a&(mask^b),mask^a))))
    if d=='relation':
        v=0
        for r in range(2):
            for c in range(2):
                q=0
                for j in range(2):q=q|(((a>>(2*r+j))&1)&((b>>(2*j+c))&1))
                v=v|(q<<(2*r+c))
        return np.where(k==0,a&b,np.where(k==1,a|b,v))
    if d in ('minmax5','minmax8','minmax16'):return np.where(k==0,np.minimum(a,b),np.maximum(a,b))
    if d=='sets':return np.where(k==0,a&b,a|b)
    if d=='tropical':return np.where(k==0,np.minimum(a,b),np.minimum(3,a+b))
    if d=='rps':return np.where((a-b)%3==1,a,b)
    if d=='sum3':return (a+b)%3
    if d=='mixed':return np.where(k==0,a&b,np.where(k==1,a|b,a^b))
    if d=='implication':return (1-a)|b
    if d=='mod3':return np.where(k==0,a+b,a*b)%3
    if d=='mul5':return a*b%5
    if d=='compare':return np.where(a==1,b,a)
    if d=='functions':return ((a>>(b&1))&1)|(((a>>((b>>1)&1))&1)<<1)
    if d=='minimax':return np.where(k==0,np.minimum(a,b),np.maximum(a,b))
    raise ValueError(d)
def scalar(d,k,a,b):
    if d=='minrps':return min(a,b) if k==0 else [[0,1,0],[1,1,2],[0,2,2]][a][b]
    if d=='nand':return int(not(a and b))
    if d in ('setext','setext16'):
        C=DOMAINS[d][0];A={i for i in range(C.bit_length()-1) if a&(1<<i)};B={i for i in range(C.bit_length()-1) if b&(1<<i)}
        R=[A&B,A|B,A^B,A-B,set(range(C.bit_length()-1))-A][k];return sum(1<<i for i in R)
    if d=='relation':
        A={(i,j) for i in range(2) for j in range(2) if a&(1<<(2*i+j))};B={(i,j) for i in range(2) for j in range(2) if b&(1<<(2*i+j))}
        R=[A&B,A|B,{(i,k) for i,j in A for q,k in B if j==q}][k];return sum(1<<(2*i+j) for i,j in R)
    if d in ('minmax5','minmax8','minmax16'):return [min,max][k](a,b)
    if d=='sets':return sum((1<<i) for i in range(2) if ([all,any][k])([bool(a&(1<<i)),bool(b&(1<<i))]))
    if d=='tropical':return min(a,b) if k==0 else min(3,a+b)
    if d=='rps':return a if (a,b) in ((1,0),(2,1),(0,2)) else b
    if d=='sum3':return (a+b)%3
    if d=='mixed':return [a*b,int(bool(a or b)),int(a!=b)][k]
    if d=='implication':return int(not a or b)
    if d=='mod3':return (a+b if k==0 else a*b)%3
    if d=='mul5':return (a*b)%5
    if d=='compare':return b if a==1 else a
    if d=='functions':
        A=[a%2,a//2];B=[b%2,b//2];return A[B[0]]+2*A[B[1]]
    if d=='minimax':return [min,max][k](a,b)
def tree(depth=None,leaves=None,rng=None):
    nodes=[]
    def build(d,n):
        i=len(nodes);nodes.append((-1,-1))
        if (d is not None and d>0) or (n is not None and n>1):
            if n is None:a=build(d-1,None);b=build(d-1,None)
            else:
                s=int(rng.integers(1,n));a=build(None,s);b=build(None,n-s)
            nodes[i]=(a,b)
        return i
    build(depth,leaves)
    return np.array(nodes)
def depth(ch,i=0):
    a,b=ch[i];return 0 if a<0 else 1+max(depth(ch,a),depth(ch,b))
def label(d,vals,ks,ch):
    v=vals.copy()
    for i in range(len(ch)-1,-1,-1):
        a,b=ch[i]
        if a>=0:v[:,i]=op(d,ks[:,i],v[:,a],v[:,b])
    return v[:,0]
def tasks(d,rng,n,ch,balance=True):
    C,K,_=DOMAINS[d];N=len(ch);lf=ch[:,0]<0
    vals=rng.integers(C,size=(n,N));ks=rng.integers(K,size=(n,N))
    if balance:
        # Exact conditional sampling under independent uniform leaf/operator draws.
        # Dynamic programming avoids exponential rejection for rare root classes.
        choices=np.array([(k,a,b) for k in range(K) for a in range(C) for b in range(C)])
        outputs=op(d,*choices.T);probs=np.zeros((N,C));weights={}
        for i in range(N-1,-1,-1):
            a,b=ch[i]
            if a<0:probs[i]=1/C
            else:
                q=probs[a,choices[:,1]]*probs[b,choices[:,2]]/K
                probs[i]=np.bincount(outputs,weights=q,minlength=C);weights[i]=q
        vals[:,0]=rng.integers(C,size=n)
        for i in range(N):
            a,b=ch[i]
            if a<0:continue
            for c in range(C):
                rows=np.flatnonzero(vals[:,i]==c)
                if not len(rows):continue
                ids=np.flatnonzero(outputs==c);q=weights[i][ids];q=q/q.sum()
                selected=choices[rng.choice(ids,size=len(rows),p=q)]
                ks[rows,i]=selected[:,0];vals[rows,a]=selected[:,1];vals[rows,b]=selected[:,2]
        y=vals[:,0].copy()
        assert np.array_equal(y,label(d,vals,ks,ch))
    else:y=label(d,vals,ks,ch)
    x=np.zeros((n,N,C+K),'f')
    x[:,lf,:C]=np.eye(C,dtype='f')[vals[:,lf]]
    x[:,~lf,C:]=np.eye(K,dtype='f')[ks[:,~lf]]
    def verify(row,i):
        a,b=ch[i]
        if a<0:return int(np.argmax(row[i,:C]))
        return scalar(d,int(np.argmax(row[i,C:])),verify(row,a),verify(row,b))
    assert np.array_equal(y,[verify(row,0) for row in x])
    return x,y
def init(d,rng,H,untied=False):
    C,K,ordered=DOMAINS[d]
    w={'self':rng.normal(0,.3/math.sqrt(H),(H,H)).astype('f'),'left':rng.normal(0,.3/math.sqrt(H),(H,H)).astype('f'),'obs':rng.normal(0,.4,(C+K,H)).astype('f'),'bias':np.zeros(H,'f'),'out':rng.normal(0,.3/math.sqrt(H),(H,C)).astype('f'),'ob':np.zeros(C,'f')}
    if ordered:w['right']=rng.normal(0,.3/math.sqrt(H),(H,H)).astype('f')
    if untied:
        for k in ('self','left','right'):
            if k in w:
                initial=w.pop(k);w[k+'_0']=initial
                for i in range(1,6):w[k+'_'+str(i)]=rng.normal(0,.3/math.sqrt(H),(H,H)).astype('f')
    return w
def forward(w,x,ch,T,noise=None,cache=False):
    B,N,_=x.shape;H=len(w['bias']);h=np.zeros((B,N,H),'f');bx=x@w['obs']+w['bias'];idx=np.flatnonzero(ch[:,0]>=0);a,b=ch[idx].T;hist=[]
    for t in range(T):
        suffix='' if 'self' in w else '_'+str(min(t,5))
        sk,lk,rk='self'+suffix,'left'+suffix,'right'+suffix
        prev=h;l=np.zeros_like(h);l[:,idx]=h[:,a];r=np.zeros_like(h);r[:,idx]=h[:,b]
        if rk in w:z=np.tanh(prev@w[sk]+l@w[lk]+r@w[rk]+bx)
        else:l+=r;z=np.tanh(prev@w[sk]+l@w[lk]+bx)
        if cache:hist.append((prev,l,r,z,sk,lk,rk))
        h=z if noise is None else z+noise[t]
    logits=h[:,0]@w['out']+w['ob'];p=np.exp(logits-logits.max(1,keepdims=True));p/=p.sum(1,keepdims=True)
    return p,(hist,x,h[:,0],idx,a,b)
def grad(w,ca,dl):
    hist,x,last,idx,a,b=ca;H=len(w['bias']);g={k:np.zeros_like(v) for k,v in w.items()};g['out']=last.T@dl;g['ob']=dl.sum(0);dh=np.zeros((len(x),x.shape[1],H),'f');dh[:,0]=dl@w['out'].T
    for prev,l,r,z,sk,lk,rk in reversed(hist):
        raw=dh*(1-z*z);f=raw.reshape(-1,H);g[sk]+=prev.reshape(-1,H).T@f;g[lk]+=l.reshape(-1,H).T@f;g['obs']+=x.reshape(-1,x.shape[-1]).T@f;g['bias']+=f.sum(0);dh=raw@w[sk].T
        q=raw[:,idx]@w[lk].T;dh[:,a]+=q
        if rk in w:g[rk]+=r.reshape(-1,H).T@f;dh[:,b]+=raw[:,idx]@w[rk].T
        else:dh[:,b]+=q
    return g
def step(w,m,v,g,t,lr):
    norm=math.sqrt(sum(float(np.sum(z*z)) for z in g.values()));s=min(1,1/max(norm,1e-12))
    for k in w:
        z=g[k]*s;m[k]=.9*m[k]+.1*z;v[k]=.999*v[k]+.001*z*z;w[k]-=lr*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
def digest(w,m,v):
    return hashlib.sha256(b''.join(z.tobytes() for a in (w,m,v) for z in a.values())).hexdigest()
def ev(d,w,kind,size,n,seed):
    rng=np.random.default_rng(seed);pall=[];ys=[];us=[];cost=0
    for _ in range(n if kind=='irregular' else 1):
        ch=tree(leaves=size,rng=rng) if kind=='irregular' else tree(depth=size);D=depth(ch);T=6 if (kind=='full' and size==3) else max(6,2*D+2);x,y=tasks(d,rng,1 if kind=='irregular' else n,ch,balance=True)
        for s in range(0,len(y),16):
            p,_=forward(w,x[s:s+16],ch,T);pall.extend(p);cost+=len(p)*len(ch)*T
        ys.extend(y);us.extend(rng.random(len(y)))
    p=np.array(pall);y=np.array(ys);a=(np.array(us)[:,None]>np.cumsum(p,1)).sum(1).clip(0,p.shape[1]-1)
    return dict(n=len(y),exact=float(p[np.arange(len(y)),y].mean()),greedy=int((p.argmax(1)==y).sum()),sampled=int((a==y).sum()),labels=np.bincount(y,minlength=p.shape[1]).tolist(),node_ticks=cost)
def run(d,seed,mode,updates,prefix,out,width=16,untied=False):
    start=time.time();tr,ar,pr=[np.random.default_rng(seed+i) for i in (10000,20000,30000)];w=init(d,np.random.default_rng(seed),width,untied);m={k:np.zeros_like(z) for k,z in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};counts=dict(wins=0,attempts=0,mixed=0,forward_node_ticks=0,backward_node_ticks=0);fork=None
    for t in range(1,updates+1):
        D=int(tr.integers(1,min(3,1+(t-1)//300)+1));ch=tree(depth=D);x,y=tasks(d,tr,24,ch);x=np.repeat(x,8,0);y=np.repeat(y,8);B=len(y);eps=pr.standard_normal((6,B,len(ch),width),dtype='f')
        p,ca=forward(w,x,ch,6,(.1 if mode=='noise10' else .3)*eps if mode in ('noise30','noise10','ce_noise') and t>prefix else None,True)
        a=(ar.random(B)[:,None]>np.cumsum(p,1)).sum(1).clip(0,p.shape[1]-1);r=(a==y).astype('f').reshape(-1,8);adv=(r-r.mean(1,keepdims=True)).reshape(-1);dl=p.copy()
        if mode.startswith('ce'):dl[np.arange(B),y]-=1;dl/=B
        else:dl[np.arange(B),a]-=1;dl*=adv[:,None]/B
        step(w,m,v,grad(w,ca,dl),t,.003);counts['wins']+=int(r.sum());counts['attempts']+=B;counts['mixed']+=int(((r.sum(1)>0)&(r.sum(1)<8)).sum());counts['forward_node_ticks']+=6*B*len(ch);counts['backward_node_ticks']+=6*B*len(ch)
        if t==prefix:fork=digest(w,m,v);print(d,seed,mode,'fork',ev(d,w,'full',3,128,90101),flush=True)
    E={f'{kind}-{size}':ev(d,w,kind,size,n,90600+size) for kind,size,n in [('full',3,128),('full',5,128),('full',8,128),('irregular',64,64),('irregular',256,64)]}
    R=dict(domain=d,seed=seed,mode=mode,width=width,untied=untied,parameters=sum(z.size for z in w.values()),updates=updates,prefix=prefix,fork=fork,counts=counts,eval=E,weights={k:z.tolist() for k,z in w.items()},seconds=time.time()-start)
    Path(out).write_text(json.dumps(R,indent=2)+'\n');print(d,seed,mode,{k:round(v['exact'],3) for k,v in E.items()},flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--domain',choices=DOMAINS,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--mode',choices=['fixed','noise30','noise10','ce','ce_noise'],required=True);p.add_argument('--updates',type=int,default=3000);p.add_argument('--prefix',type=int,default=1800);p.add_argument('--out',required=True);p.add_argument('--width',type=int,default=16);p.add_argument('--untied',action='store_true');a=p.parse_args();run(a.domain,a.seed,a.mode,a.updates,a.prefix,a.out,a.width,a.untied)
