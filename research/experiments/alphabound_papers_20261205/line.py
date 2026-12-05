"""Paired exact line IDA* with on-demand, exact per-cut quotient distances."""
from collections import Counter
from functools import lru_cache
import itertools
import json
import random
import sys
import time
from pathlib import Path

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'alphabound_residual_20261205'))
import seven as ref

@lru_cache(200000)
def basis(rows):
    piv={}
    for row in rows:
        for b in sorted(piv,reverse=True):
            if row>>b&1:row^=piv[b]
        if not row:continue
        b=row.bit_length()-1
        for j in piv:
            if piv[j]>>b&1:piv[j]^=row
        piv[b]=row
    return tuple(piv[b] for b in sorted(piv,reverse=True))

def neighbors(key):
    for side in range(2):
        a,b=key[side],key[1-side]
        xs=[0]
        for v in a:xs += [x^v for x in xs]
        for x in xs[1:]:
            for mask in range(1,1<<len(b)):
                new=basis(tuple(y^x if mask>>i&1 else y for i,y in enumerate(b)))
                yield (a,new) if side==0 else (new,a)

def rank_sum(key,split):
    left=(1<<split)-1
    return len(basis(tuple(x&~left for x in key[0])))+len(basis(tuple(x&left for x in key[1])))

class Cut:
    def __init__(self,identity,split):
        self.split=split
        home=(basis(identity[:split]),basis(identity[split:]))
        self.exact={v:1 for v in neighbors(home)}
        self.exact[home]=0
        self.failed={}
    def within(self,key,k):
        if key in self.exact:return self.exact[key]<=k
        if k<=1 or self.failed.get(key,-1)>=k or rank_sum(key,self.split)>k:return False
        for v in neighbors(key):
            if self.within(v,k-1):return True
        self.failed[key]=k
        return False
    def cost(self,key):
        value=self.exact.get(key)
        if value is not None:return value
        k=max(2,rank_sum(key,self.split))
        while not self.within(key,k):k+=1
        self.exact[key]=k
        return k

def solve(target,gates,h):
    nodes=0
    def dfs(m,k,prev):
        nonlocal nodes
        nodes+=1
        if m==ref.identity:return ()
        if k==0 or h(m)>k:return None
        for g in gates:
            if g==prev:continue
            tail=dfs(ref.move(m,g),k-1,g)
            if tail is not None:return (g,)+tail
    for k in range(10):
        route=dfs(target,k,None)
        if route is not None:
            m=target
            for g in route:m=ref.move(m,g)
            assert m==ref.identity
            return len(route),nodes
    raise AssertionError('missing construction')

def ball(root,gates):
    seen={root:0};layer=[root]
    for k in range(1,5):
        nxt=[]
        for m in layer:
            for g in gates:
                v=ref.move(m,g)
                if v not in seen:seen[v]=k;nxt.append(v)
        layer=nxt
    return seen

def run(n,cache_test):
    ref.n=n;ref.identity=tuple(1<<i for i in range(n))
    gates=[(i,j) for i in range(n) for j in range(n) if abs(i-j)==1]
    rng=random.Random(51108+n)
    targets=[]
    while len(targets)<(24 if cache_test else 12):
        path=rng.choices(gates,k=9)
        if len(set(itertools.chain.from_iterable(path)))!=n:continue
        m=ref.identity
        for g in path:m=ref.move(m,g)
        if len(targets)<12 or m not in targets:targets.append(m)
    goal=ball(ref.identity,gates)
    truth=[]
    for m in targets:
        f=ball(m,gates)
        truth.append(min([9]+[goal[x]+f[x] for x in goal.keys() & f.keys()]))
    for exact in [False,True,True,False]:
        basis.cache_clear()
        start=time.monotonic()
        cuts=[Cut(ref.identity,s) for s in range(1,n)] if exact else []
        setup=time.monotonic()-start
        @lru_cache(None)
        def projected_rank(left,right):
            return len(basis(left))+len(basis(right))
        def make_bound():
            @lru_cache(None)
            def bound(m):
                total=0
                for s in range(1,n):
                    if exact:
                        key=basis(m[:s]),basis(m[s:])
                        total+=cuts[s-1].cost(key)
                    elif cache_test:
                        mask=(1<<s)-1
                        total+=projected_rank(tuple(x&~mask for x in m[:s]),tuple(x&mask for x in m[s:]))
                    else:total+=rank_sum((m[:s],m[s:]),s)
                return max(total,ref.missing(m),ref.lmc(m,True))
            return bound
        timings=[]
        for panel in ((0,0,1) if cache_test else (0,0)):
            warm=bool(timings)
            bound=make_bound()
            start=time.monotonic()
            results=[solve(m,gates,bound) for m in targets[12*panel:12*(panel+1)]]
            elapsed=time.monotonic()-start
            assert [d for d,_ in results]==truth[12*panel:12*(panel+1)]
            timings.append(dict(seconds=elapsed,nodes=sum(v for _,v in results),width=n,warm=warm,panel=panel))
        print(json.dumps(dict(width=n,exact=exact,setup=setup,timings=timings,depths=truth,targets=targets,
                              cut_keys=[len(c.exact) for c in cuts])),flush=True)

if __name__=='__main__':
    for n in range(5,9):run(n,'--cache-test' in sys.argv)
