from functools import lru_cache
from itertools import combinations
import json,time
def words(n,k):
    """All fixed-request-order matchings, duplicate operands and dummies quotient."""
    a=[0]*n
    def rec(start,remaining):
        if start==k+1:
            yield tuple(a);return
        for i,j in combinations(remaining,2):
            a[i]=a[j]=start
            yield from rec(start+1,[x for x in remaining if x!=i and x!=j])
            a[i]=a[j]=0
    yield from rec(1,list(range(n)))

def formula(w,k):
    pos={a:[i for i,x in enumerate(w) if x==a] for a in range(1,k+1)}
    # Each interval contributes one per unused token, two per nested pair, one per crossing pair.
    gap=sum(b-a-1 for a,b in pos.values())
    cross=sum(a<c<b<d or c<a<d<b for i,(a,b) in pos.items() for j,(c,d) in pos.items() if i<j)
    opt=gap-cross; extra=0
    for i,(a,b) in pos.items():
        # Gap c means after original coordinate c (original active-token order).
        # An interval containing all of A adds baseline 2, not penalty.
        extra+=min(sum(u<=c<v and not (u<a<b<v) for j,(u,v) in pos.items() if j>i) for c in range(a,b))
    return opt,opt+2*extra

@lru_cache(None)
def dp(w,i,k):
    if i>k:return 0
    a=w.index(i);b=w.index(i,a+1);g=w[a+1:b]
    return len(g)+min(dp(w[:a]+g[:c]+(0,0)+g[c:]+w[b+1:],i+1,k) for c in range(len(g)+1))

def run(n,k):
    start=time.monotonic(); count=0;best=None;viol=0
    for w in words(n,k):
        o,j=formula(w,k);d=dp(w,1,k)
        assert j==d,(w,o,j,d)
        assert o<=j<=2*o
        count+=1
        if o and (best is None or j*best['opt']>best['jit']*o):
            best=dict(word=w,opt=o,jit=j,ratio=j/o)
    out=dict(n=n,k=k,count=count,witness=best,seconds=time.monotonic()-start,cache=dp.cache_info()._asdict())
    dp.cache_clear()
    return out
if __name__=='__main__':
    for n,k in [(n,k) for n in range(2,9) for k in range(1,n//2+1)]+[(10,5)]:
        print(json.dumps(run(n,k)),flush=True)
