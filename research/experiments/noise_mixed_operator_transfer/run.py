import argparse,copy,hashlib,json,math,time
from pathlib import Path
import numpy as np
import trainer as tr
D='mixed_min_rps'
tr.DOMAINS[D]=(3,2,False)
def op(k,a,b):
    return np.where(k==0,np.minimum(a,b),np.where((a-b)%3==1,a,b))
TABS=np.array([[[min(a,b) for b in range(3)] for a in range(3)],[[0,1,0],[1,1,2],[0,2,2]]])
assert np.array_equal(TABS,op(np.arange(2)[:,None,None],np.arange(3)[None,:,None],np.arange(3)[None,None,:]))
CHOICES=np.array([(a,b) for a in range(3) for b in range(3)])
def encode(ch,leaf,ks):
    lf=ch[:,0]<0;x=np.zeros((len(leaf),len(ch),5),'f')
    x[:,lf,:3]=np.eye(3,dtype='f')[leaf]
    x[:,~lf,3:]=np.eye(2,dtype='f')[ks[:,~lf]]
    return x
def oracle(ch,x):
    # Independent literal lookup, topologically ordered tree/DAG root first.
    vals=np.zeros(x.shape[:2],int)
    lf=ch[:,0]<0;vals[:,lf]=x[:,lf,:3].argmax(2)
    ks=x[:,:,3:].argmax(2)
    for i in range(len(ch)-1,-1,-1):
        a,b=ch[i]
        if a>=0:vals[:,i]=TABS[ks[:,i],vals[:,a],vals[:,b]]
    return vals
def fixed_tags(rng,ch,n,kind):
    k=np.zeros((n,len(ch)),int);gate=ch[:,0]>=0
    if kind in ('hom0','hom1'):
        tag=int(kind[-1]);k[:,gate]=tag
    elif kind=='hombalanced':
        assert n%2==0;k[n//2:,gate]=1
    else:
        k[:,gate]=rng.integers(2,size=(n,gate.sum()))
        if gate.sum()>1:
            bad=(k[:,gate].min(1)==k[:,gate].max(1))
            while bad.any():
                k[np.ix_(bad,gate)]=rng.integers(2,size=(bad.sum(),gate.sum()))
                bad=(k[:,gate].min(1)==k[:,gate].max(1))
    return k
def balanced(ch,rng,k):
    # Sample exact uniform iid leaves conditional on a uniform root label,
    # with externally drawn operator tags (no label input).
    B,N=k.shape;gate=ch[:,0]>=0;prob=np.zeros((B,N,3))
    rows=np.arange(B)
    for i in range(N-1,-1,-1):
        a,b=ch[i]
        if a<0:prob[:,i]=1/3
        else:
            mass=prob[:,a,CHOICES[:,0]]*prob[:,b,CHOICES[:,1]]
            v=TABS[k[:,i,None],CHOICES[:,0],CHOICES[:,1]]
            for c in range(3):prob[:,i,c]=np.sum(mass*(v==c),axis=1)
    vals=np.zeros((B,N),int);vals[:,0]=rng.integers(3,size=B)
    for i in range(N):
        a,b=ch[i]
        if a<0:continue
        mass=prob[:,a,CHOICES[:,0]]*prob[:,b,CHOICES[:,1]]
        v=TABS[k[:,i,None],CHOICES[:,0],CHOICES[:,1]]
        mass*=v==vals[:,i,None];mass/=mass.sum(1,keepdims=True)
        idx=np.minimum(8,(rng.random(B)[:,None]>mass.cumsum(1)).sum(1))
        vals[:,a],vals[:,b]=CHOICES[idx].T
    x=encode(ch,vals[:,~gate],k);assert np.array_equal(vals,oracle(ch,x))
    return x,vals
def tasks(ch,rng,n,kind,bal=True):
    k=fixed_tags(rng,ch,n,kind)
    return balanced(ch,rng,k) if bal else uniform(ch,rng,k)
def uniform(ch,rng,k):
    x=encode(ch,rng.integers(3,size=(len(k),int((ch[:,0]<0).sum()))),k)
    return x,oracle(ch,x)
def enum(ch,mixed=False,tag=0):
    n=int((ch[:,0]<0).sum());l=np.array(np.unravel_index(np.arange(3**n),(3,)*n)).T
    g=ch[:,0]>=0;m=int(g.sum())
    tags=np.array(np.unravel_index(np.arange(2**m),(2,)*m)).T[1:-1] if mixed else np.full((1,m),tag)
    k=np.zeros((len(tags)*len(l),len(ch)),int);k[:,g]=np.repeat(tags,len(l),axis=0)
    x=encode(ch,np.tile(l,(len(tags),1)),k);return x,oracle(ch,x)
def dag(rng,n=100):
    # Node n+7 is root; reverse to children-after-parent topological order.
    ch=[(-1,-1)]*8
    for i in range(n):
        a,b=rng.integers(len(ch),size=2);ch.append((a,b))
    ch=np.array(ch[::-1]);g=ch[:,0]>=0;ch[g]=len(ch)-1-ch[g]
    return ch
def depth(ch):
    ds=np.zeros(len(ch),int)
    for i in range(len(ch)-1,-1,-1):
        a,b=ch[i]
        if a>=0:ds[i]=1+max(ds[a],ds[b])
    return int(ds.max())
def flip_pairs(ch,rng,n):
    # Flip a non-root operator, preserve leaves, topology and other tags.
    # Rejection is only for evaluation, never training.
    xs=[];ys=[];gate=np.flatnonzero(ch[:,0]>=0)[1:];assert len(gate)>0
    while len(xs)<n:
        x,y=tasks(ch,rng,128,'mixed',False)
        x2=x.copy();idx=rng.choice(gate,size=len(x));x2[np.arange(len(x)),idx,3:]=x2[np.arange(len(x)),idx,3:][:,::-1]
        y2=oracle(ch,x2)
        g=ch[:,0]>=0;tag=x2[:,g,3:].argmax(2)
        ok=np.flatnonzero((y[:,0]!=y2[:,0])&(tag.min(1)!=tag.max(1)))
        for i in ok:
            xs.append([x[i],x2[i]]);ys.append([y[i],y2[i]])
            if len(xs)==n:break
    return np.array(xs).reshape(2*n,len(ch),5),np.array(ys).reshape(2*n,len(ch))
def banks():
    rng=np.random.default_rng(504016);out={}
    for d in [1,3]:
        c=tr.tree(depth=d)
        for k in [0,1]:out[f'hom{k}-d{d}-enum']=[(c,*enum(c,tag=k))]
    c=tr.tree(depth=2);out['mixed-d2-enum']=[(c,*enum(c,mixed=True))]
    for d in [3,8]:
        c=tr.tree(depth=d)
        for bal in [False,True]:
            out[f'mixed-d{d}-{"balanced" if bal else "uniform"}']=[(c,*tasks(c,rng,512,'mixed',bal))]
    out['mixed-irregular256']=[]
    for _ in range(8):
        c=tr.tree(leaves=256,rng=rng);out['mixed-irregular256'].append((c,*tasks(c,rng,64,'mixed',True)))
    out['mixed-dag100']=[]
    for _ in range(8):
        c=dag(rng);out['mixed-dag100'].append((c,*tasks(c,rng,64,'mixed',False)))
    # Counterfactual pairs at native depth and OOD depth, DAG root-changing.
    for d in [3,8]:
        c=tr.tree(depth=d);out[f'flip-d{d}']=[(c,*flip_pairs(c,rng,128))]
    c=dag(rng);out['flip-dag100']=[(c,*flip_pairs(c,rng,128))]
    return out
def predict(w,x,c,T):
    h=np.zeros((len(x),len(c),len(w['bias'])),'f')
    bx=x@w['obs']+w['bias'];idx=np.flatnonzero(c[:,0]>=0);a,b=c[idx].T
    for _ in range(T):
        nb=np.zeros_like(h);nb[:,idx]=h[:,a]+h[:,b];h=np.tanh(h@w['self']+nb@w['left']+bx)
    logits=h@w['out']+w['ob'];p=np.exp(logits-logits.max(-1,keepdims=True));return p/p.sum(-1,keepdims=True)
def evaluate(w,b):
    out={}
    for name,rows in b.items():
        n=good=allg=gc=gn=pair=0;label=np.zeros(3,int);labelgood=label.copy();expected=0;has=hashlib.sha256()
        for c,x,y in rows:
            has.update(c.tobytes());has.update(x.tobytes());has.update(y.tobytes())
            T=6 if depth(c)<=3 else 2*(depth(c)+1);g=c[:,0]>=0
            for i in range(0,len(x),32):
                z=y[i:i+32];p=predict(w,x[i:i+32],c,T);pr=p.argmax(-1);right=pr==z
                n+=len(z);good+=int(right[:,0].sum());gc+=int(right[:,g].sum());gn+=int(right[:,g].size);allg+=int(right[:,g].all(1).sum())
                label+=np.bincount(z[:,0],minlength=3);labelgood+=np.bincount(z[right[:,0],0],minlength=3)
                expected+=float(p[np.arange(len(z)),0,z[:,0]].sum())
                if name.startswith('flip'):pair+=int(right[:,0].reshape(-1,2).all(1).sum())
        out[name]=dict(n=n,greedy=good,expected=expected/n,classes=label.tolist(),correct_by_class=labelgood.tolist(),gate_correct=gc,gate_count=gn,all_gates=allg,pair_both=pair if name.startswith('flip') else None,bank_sha256=has.hexdigest())
    return out
def qualify(e):
    return all(e[f'hom{k}-d1-enum']['greedy']==9 and min(np.array(e[f'hom{k}-d3-enum']['correct_by_class'])/e[f'hom{k}-d3-enum']['classes'])>=.99 for k in [0,1])
def counts():
    return dict(wins=0,attempts=0,mixed_reward=0,forward_node_ticks=0,backward_node_ticks=0)
def train(w,m,v,rngs,mode,start,end,mixed):
    trng,ar,pr=rngs;count=counts()
    for t in range(start+1,end+1):
        Dp=int(trng.integers(1,min(3,1+(t-1)//300)+1));ch=tr.tree(depth=Dp)
        # Use exactly same depth stream across continuation conditions.
        # Independent per-batch task RNG prevents rejection-driven divergence.
        br=np.random.default_rng(int(trng.integers(2**63)))
        k=np.zeros((24,len(ch)),int);g=ch[:,0]>=0;k[12:,g]=1
        if mixed and Dp>=2:
            k[6:18]=fixed_tags(br,ch,12,'mixed')
        x,y=balanced(ch,br,k);y=y[:,0];x=np.repeat(x,8,0);y=np.repeat(y,8);B=len(y)
        eps=pr.standard_normal((6,B,len(ch),len(w['bias'])),dtype='f')
        p,ca=tr.forward(w,x,ch,6,.3*eps if mode in ('noise30','ce_noise') and t>1800 else None,True)
        act=(ar.random(B)[:,None]>np.cumsum(p,1)).sum(1).clip(0,2);r=(act==y).astype('f').reshape(-1,8);adv=(r-r.mean(1,keepdims=True)).reshape(-1);dl=p.copy()
        if mode.startswith('ce'):dl[np.arange(B),y]-=1;dl/=B
        else:dl[np.arange(B),act]-=1;dl*=adv[:,None]/B
        tr.step(w,m,v,tr.grad(w,ca,dl),t,.003);count['wins']+=int(r.sum());count['attempts']+=B;count['mixed_reward']+=int(((r.sum(1)>0)&(r.sum(1)<8)).sum());count['forward_node_ticks']+=6*B*len(ch);count['backward_node_ticks']+=6*B*len(ch)
    return count
def main(a):
    now=time.time();b=banks();seed=a.seed;mode=a.mode;path=Path(a.out)
    if a.phase==1:
        w=tr.init(D,np.random.default_rng(seed),16);m={k:np.zeros_like(v) for k,v in w.items()};v=copy.deepcopy(m);rngs=[np.random.default_rng(seed+i) for i in [10000,20000,30000]]
        c0=train(w,m,v,rngs,mode,0,1800,False);fork=tr.digest(w,m,v);c1=train(w,m,v,rngs,mode,1800,3000,False);e=evaluate(w,b)
        res=dict(seed=seed,mode=mode,phase=1,fork_prefix=fork,checkpoint_sha=tr.digest(w,m,v),qualified=qualify(e),eval=e,counts={k:c0[k]+c1[k] for k in c0},weights={k:x.tolist() for k,x in w.items()},m={k:x.tolist() for k,x in m.items()},v={k:x.tolist() for k,x in v.items()},rng=[r.bit_generator.state for r in rngs],seconds=time.time()-now)
    else:
        src=json.loads(Path(a.source).read_text());assert src['seed']==seed and src['mode']==mode
        w,m,v=({k:np.array(x,'f') for k,x in src[key].items()} for key in ['weights','m','v'])
        assert tr.digest(w,m,v)==src['checkpoint_sha'];rngs=[np.random.default_rng() for _ in range(3)]
        for r,s in zip(rngs,src['rng']):r.bit_generator.state=s
        counts0=train(w,m,v,rngs,mode,3000,4200,a.mixed)
        e=evaluate(w,b);res=dict(seed=seed,mode=mode,phase=2,mixed=a.mixed,fork=src['checkpoint_sha'],qualified=qualify(e),eval=e,counts=counts0,weights={k:x.tolist() for k,x in w.items()},seconds=time.time()-now)
    path.write_text(json.dumps(res)+'\n');print(seed,mode,a.phase,a.mixed,res['qualified'],[(k,v['greedy']/v['n']) for k,v in e.items() if k.startswith('mixed')],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--mode',choices=['fixed','noise30','ce','ce_noise'],required=True);p.add_argument('--phase',type=int,choices=[1,2],default=1);p.add_argument('--mixed',action='store_true');p.add_argument('--source');p.add_argument('--out',required=True);main(p.parse_args())
