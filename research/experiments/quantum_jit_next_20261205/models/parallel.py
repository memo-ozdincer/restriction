import itertools as it,collections as co,json,time
from pathlib import Path
def matchings(edges):
    def rec(i,used,M):
        if i==len(edges):
            if M: yield tuple(M)
            return
        yield from rec(i+1,used,M)
        a,b=edges[i]
        if a not in used and b not in used:
            yield from rec(i+1,used|{a,b},M+[edges[i]])
    return list(rec(0,set(),[]))
def run(n,edges,strict=False):
    E=set(map(tuple,edges));ps=list(it.permutations(range(n)));A=[p for p in ps if all(tuple(sorted((p[a],p[b]))) in E for a,b in E)]
    M=matchings(edges)
    def nbr(p):
        for m in M:
            q=list(p)
            for a,b in m:q[a],q[b]=q[b],q[a]
            yield tuple(q),m
    d={p:0 for p in A};q=co.deque(A)
    while q:
        p=q.popleft()
        for v,m in nbr(p):
            if v not in d:d[v]=d[p]+1;q.append(v)
    assert len(d)==len(ps)
    dd=[[0 if i==j else n for j in range(n)]for i in range(n)]
    for a,b in E:dd[a][b]=dd[b][a]=1
    for k in range(n):
        for i in range(n):
            for j in range(n):dd[i][j]=min(dd[i][j],dd[i][k]+dd[k][j])
    for p in sorted(ps,key=lambda p:d[p]):
        if d[p]==0:continue
        good=[(v,m)for v,m in nbr(p)if d[v]==d[p]-1]
        for a,b in edges:
            dist=dd[p.index(a)][p.index(b)]
            if dist<=1:continue
            def is_jit(v,m):
                if dd[v.index(a)][v.index(b)]>=dist:return False
                if strict:
                    for i,j in m:
                        w=list(p);w[i],w[j]=w[j],w[i]
                        if dd[w.index(a)][w.index(b)]>=dist:return False
                return True
            if not any(is_jit(v,m) for v,m in good):
                return dict(n=n,edges=edges,status='counterexample',matchings=len(M),layout=p,gate=(a,b),d=d[p],dist=dist,optimal_first_layers=[m for v,m in good])
    return dict(n=n,edges=edges,status='proved',matchings=len(M),orbit_diameter=max(d.values()))
if __name__=='__main__':
  source=Path(__file__).resolve().parents[2]/'quantum_jit_characterization_20261205/theory/result.jsonl'
  for r in map(json.loads,open(source)):
    start=time.monotonic()
    import sys
    x=run(r['n'],r['edges'],strict='--strict' in sys.argv);x.update(sequential=r['status'],seconds=time.monotonic()-start)
    print(json.dumps(x),flush=True)
