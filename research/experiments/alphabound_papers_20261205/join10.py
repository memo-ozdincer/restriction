"""Orbit BFS for C5 join C5, retaining all target adjacency graphs on the hardware."""
from collections import Counter
from itertools import combinations
import json
import math

pairs=list(combinations(range(10),2))
index={edge:i for i,edge in enumerate(pairs)}
def edge(a,b):
    return index[tuple(sorted((a,b)))]
home=sum(1<<edge(k+i,k+(i+1)%5) for k in (0,5) for i in range(5))
physical=[p for p in pairs if not home>>index[p]&1]
# A swap permutes eight disjoint pairs of unordered-pair bits.
moves=[]
for a,b in physical:
    swaps=[(edge(a,i),edge(b,i)) for i in range(10) if i not in (a,b)]
    moves.append(swaps)
def apply(state,swaps):
    out=state
    for i,j in swaps:
        if ((state>>i)^(state>>j))&1:out^=(1<<i)|(1<<j)
    return out
q=[home];dist={home:0};trans=[]
for state in q:
    ns=[]
    for swaps in moves:
        child=apply(state,swaps)
        if child not in dist:dist[child]=dist[state]+1;q.append(child)
        ns.append(child)
    trans.append(ns)
assert len(q)==math.factorial(10)//200
checks=0
for state,ns in zip(q,trans):
    violated=home & ~state
    for i,j in pairs:
        if not violated>>edge(i,j)&1:continue
        checks+=1
        for (a,b),child in zip(physical,ns):
            if dist[child]+1!=dist[state]:continue
            def move(v):return b if a==v else a if b==v else v
            if tuple(sorted((move(i),move(j)))) in physical:break
        else:raise AssertionError((state,i,j))
print(json.dumps(dict(states=len(q),layouts=len(q)*200,degree=len(physical),
                     checked=checks,distance_histogram=Counter(dist.values()))))
