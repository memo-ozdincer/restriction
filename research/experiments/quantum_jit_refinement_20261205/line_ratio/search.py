import random,json,itertools as it,time,sys
from functools import lru_cache

def kend(p):
    return sum(a>b for i,a in enumerate(p) for b in p[i+1:])

def jit(p,seq,budget,cap=300000):
    # Exact: state after each gate, with min spent swaps per layout. Any
    # state over budget may never lead to a route within budget.
    states={p:0};maxcount=1
    for t,(a,b) in enumerate(seq):
        new={}
        for q,c in states.items():
            l,r=sorted((q.index(a),q.index(b)));g=r-l-1;c+=g
            if c>budget:continue
            interior=q[l+1:r]
            for k in range(g+1):
                v=q[:l]+interior[:k]+(q[l],q[r])+interior[k:]+q[r+1:]
                if c<new.get(v,budget+1):new[v]=c
        if not new:return dict(status='over_budget',t=t+1,maxcount=maxcount)
        if len(new)>cap:return dict(status='cap',t=t+1,maxcount=max(maxcount,len(new)))
        states=new;maxcount=max(maxcount,len(new))
    return dict(status='solved',cost=min(states.values()),maxcount=maxcount)

def make(rng,n,k):
    p=list(range(n))
    for _ in range(k):
        j=rng.randrange(n-1);p[j],p[j+1]=p[j+1],p[j]
    return tuple(p)

def run(n,num,seed):
    rng=random.Random(seed);hits=0;best=0;caps=0;start=time.monotonic()
    for i in range(num):
        p=make(rng,n,rng.randint(n//2,2*n))
        u=min(kend(p),n*(n-1)//2-kend(p))
        if not u:continue
        seq=[(j,j+1) for j in range(n-1)]
        # Give each gate several chances and bias initial order toward
        # currently separated requests.
        seq2=[]
        for epoch in range(5):
            rng.shuffle(seq);seq2.extend(seq)
        r=jit(p,seq2,2*u)
        if r['status']=='cap':caps+=1;continue
        if r['status']=='over_budget':
            z=dict(n=n,index=i,seed=seed,p=p,seq=seq2,opt_upper=u,**r)
            print(json.dumps(z),flush=True);hits+=1
            return
        ratio=r['cost']/u
        if ratio>best:
            best=ratio
            print(json.dumps(dict(n=n,index=i,seed=seed,p=p,seq=seq2,opt_upper=u,ratio_lower=ratio,**r)),flush=True)
    print(json.dumps(dict(n=n,done=True,num=num,caps=caps,best=best,hits=hits,seconds=time.monotonic()-start)),flush=True)
if __name__=='__main__':
    for n in (8,10,12,16,20):run(n,200,20261205+n)
