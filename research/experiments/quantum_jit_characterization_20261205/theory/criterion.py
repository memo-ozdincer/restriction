import itertools as it
import collections as co
import json
from pathlib import Path
import sys
def criterion(n,edges):
    E=set(tuple(sorted(e)) for e in edges)
    # target orbit consists of all automorphism permutations, with logical labels equal physical ids at identity.
    ps=list(it.permutations(range(n)))
    aut=[p for p in ps if all(tuple(sorted((p[a],p[b]))) in E for a,b in E)]
    def neighbors(p):
        for a,b in edges:
            q=list(p);q[a],q[b]=q[b],q[a];yield tuple(q),(a,b)
    d={p:0 for p in aut};q=co.deque(aut)
    while q:
        p=q.popleft()
        for v,e in neighbors(p):
            if v not in d:d[v]=d[p]+1;q.append(v)
    assert len(d)==len(ps)
    dd=[[0 if i==j else n for j in range(n)] for i in range(n)]
    for a,b in edges:dd[a][b]=dd[b][a]=1
    for k in range(n):
        for i in range(n):
            for j in range(n):dd[i][j]=min(dd[i][j],dd[i][k]+dd[k][j])
    for p in ps:
        if d[p]==0:continue
        good=[v for v,e in neighbors(p) if d[v]==d[p]-1]
        for a,b in edges:
            dist=dd[p.index(a)][p.index(b)]
            if dist>1 and not any(dd[v.index(a)][v.index(b)]<dist for v in good):
                return dict(n=n,edges=edges,status='counterexample',layout=p,pair=[a,b],orbit_distance=d[p],pair_distance=dist,automorphisms=len(aut),geodesic_first_swaps=[e for v,e in neighbors(p) if d[v]==d[p]-1],jit_first_swaps=[e for v,e in neighbors(p) if dd[v.index(a)][v.index(b)]<dist])
    return dict(n=n,edges=edges,status='proved',layouts=len(ps),automorphisms=len(aut),diameter=max(d.values()))
if __name__=='__main__':
    root=Path(__file__).resolve().parents[2]/'quantum_routing_graphs_20261205'
    for fname in ('graphs.jsonl','six.jsonl'):
        for r in map(json.loads,open(root/fname)):
            result=criterion(r['n'],r['edges']);result['previous']=r['status'];print(json.dumps(result),flush=True)
