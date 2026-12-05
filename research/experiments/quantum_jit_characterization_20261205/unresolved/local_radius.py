"""Find exact local (distance<=2 or3) obstructions without enumerating all layouts.

By token relabeling, any orbit-distance-r witness can be assumed within radius r of
identity. Membership in target orbit is directly equivalent to edge-preserving
permutation. Check every possible greedy first swap, then whether <=r-1 additional
swaps reaches orbit. We stop at first exact negative; no absence⇒universal claim.
"""
import itertools as it,json,collections,time
def radius(E,n,max_r=2):
 E=sorted({tuple(sorted(e))for e in E});S=set(E);g=[[0 if a==b else(1 if tuple(sorted((a,b)))in S else n)for b in range(n)]for a in range(n)]
 for k in range(n):
  for i in range(n):
   for j in range(n):g[i][j]=min(g[i][j],g[i][k]+g[k][j])
 def hint(p):return all(tuple(sorted((p[i],p[j])))in S for i,j in E)
 def nbr(p):
  for i,j in E:
   q=list(p);q[i],q[j]=q[j],q[i];yield tuple(q)
 def reach(p,r):
  if hint(p):return True
  if not r:return False
  return any(reach(q,r-1)for q in nbr(p))
 I=tuple(range(n));Q={I};seen={I};total=0
 for r in range(1,max_r+1):
  nxt={q for p in Q for q in nbr(p)if q not in seen};seen.update(nxt)
  for x in sorted(nxt):
   total+=1
   # identity distance r is known; other orbit may shorten.
   if reach(x,r-1):continue
   shortest=[q for q in nbr(x)if reach(q,r-1)];assert shortest
   ix={a:i for i,a in enumerate(x)}
   for a,b in E:
    d=g[ix[a]][ix[b]]
    if d>1 and not any(g[q.index(a)][q.index(b)]<d for q in shortest):
     return dict(status='counterexample',distance=r,layout=x,gate=[a,b],tested=total)
  Q=nxt
 return dict(status='no_obstruction_within_radius',radius=max_r,tested=total)
def complete_minus(n,removed):
 rem={tuple(sorted(e))for e in removed}
 return [e for e in it.combinations(range(n),2)if e not in rem]
def cycle(n):return [(i,(i+1)%n)for i in range(n)]
def graphs():
 for n in range(6,13):
  yield f'complement_cycle{n}',n,complete_minus(n,cycle(n))
  yield f'complement_path{n}',n,complete_minus(n,[(i,i+1)for i in range(n-1)])
 for d in (3,4):
  n=1<<d
  yield f'cube{d}',n,[(i,i^(1<<j))for i in range(n)for j in range(d)if i<i^(1<<j)]
 for k in (5,6):
  P=list(it.combinations(range(k),2));n=len(P)
  yield f'johnson_{k}_2',n,[(i,j)for i,j in it.combinations(range(n),2)if len(set(P[i])&set(P[j]))==1]
  yield f'kneser_{k}_2',n,[(i,j)for i,j in it.combinations(range(n),2)if not set(P[i])&set(P[j])]
 for k in (3,4):
  P=list(it.product(range(k),repeat=2));n=len(P)
  yield f'rook_{k}',n,[(i,j)for i,j in it.combinations(range(n),2)if P[i][0]==P[j][0] or P[i][1]==P[j][1]]
 for n in (6,7,8,9,10,11,12):
  yield f'cycle{n}',n,cycle(n)
 for k in (2,3):
  n=5*k
  yield f'cycle5_join_{k}',n,complete_minus(n,[(5*i+a,5*i+b)for i in range(k)for a,b in cycle(5)])
if __name__=='__main__':
 for name,n,E in graphs():
  # valid join family is already known, use n10 control only; within radius2 could be expensive n15
  if name=='cycle5_join_3':continue
  t=time.monotonic();r=radius(E,n,2)
  print(json.dumps(dict(name=name,n=n,edges=E,seconds=time.monotonic()-t,**r)),flush=True)
