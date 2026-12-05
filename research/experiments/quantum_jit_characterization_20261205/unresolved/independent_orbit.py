"""Pure-Python orbit calculation, independent from NumPy vector criterion."""
import itertools as it,json,collections
def audit(row):
 n=row['n'];P=list(it.permutations(range(n)));E={tuple(sorted(e)) for e in row['edges']};g=[[0 if a==b else (1 if tuple(sorted((a,b)))in E else n) for b in range(n)]for a in range(n)]
 for k in range(n):
  for i in range(n):
   for j in range(n):g[i][j]=min(g[i][j],g[i][k]+g[k][j])
 def adj(p):
  for i,j in E:
   q=list(p);q[i],q[j]=q[j],q[i];yield tuple(q)
 A=[p for p in P if {tuple(sorted((p[i],p[j]))) for i,j in E}==E]
 D={p:0 for p in A};Q=collections.deque(A)
 while Q:
  p=Q.popleft()
  for q in adj(p):
   if q not in D:D[q]=D[p]+1;Q.append(q)
 assert len(D)==len(P)
 bad=[];count=0
 for p in P:
  for a,b in E:
   gd=g[p.index(a)][p.index(b)]
   if gd<=1:continue
   count+=1
   if not any(g[q.index(a)][q.index(b)]<gd and D[q]==D[p]-1 for q in adj(p)):
    bad.append(dict(distance=D[p],layout=p,gate=[a,b]))
 return dict(index=row['index'],n=n,edges=row['edges'],status='counterexample' if bad else 'proved',automorphisms=len(A),checks=count,bad_count=len(bad),witness=min(bad,key=lambda r:r['distance']) if bad else None)
out=[audit(r) for r in json.load(open('input.json'))]
native={r['index']:r for r in map(json.loads,open('orbit6.jsonl'))}
for r in out:
 assert native[r['index']]['status']==r['status']
 assert native[r['index']]['bad_count']==r['bad_count']
 assert native[r['index']]['orbit_size']==r['automorphisms']
json.dump(out,open('independent_orbit.json','w'),indent=2)
print([(r['index'],r['status'],r['checks'],r['bad_count']) for r in out])
