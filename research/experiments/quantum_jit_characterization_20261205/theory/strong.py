"""Check stronger criterion: exact hardware metric equals unrestricted orbit metric."""
import json,itertools as it,collections as co
from criterion import criterion
def run(n,edges):
 E=tuple(tuple(sorted(e)) for e in edges); S=set(E)
 ps=list(it.permutations(range(n)))
 aut=[p for p in ps if all(tuple(sorted((p[a],p[b]))) in S for a,b in S)]
 def bfs(operators):
  d={p:0 for p in aut};q=co.deque(aut)
  while q:
   p=q.popleft()
   for a,b in operators:
    v=list(p);v[a],v[b]=v[b],v[a];v=tuple(v)
    if v not in d:d[v]=d[p]+1;q.append(v)
  return d
 local=bfs(E);global_=bfs(list(it.combinations(range(n),2)))
 return dict(equal=(local==global_),gap=max(local[p]-global_[p] for p in ps))
if __name__=='__main__':
 for r in map(json.loads,open('result.jsonl')):
  print(json.dumps(dict(**r,**run(r['n'],r['edges']))),flush=True)
