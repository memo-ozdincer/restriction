import itertools as it,collections,json

def check(n,cycle):
 E=[(i,i+1) for i in range(n-1)]
 if cycle:E.append((0,n-1))
 I=tuple(range(n))
 A={I,I[::-1]} if not cycle else {tuple((a+s*i)%n for i in range(n))for a in range(n)for s in (-1,1)}
 p=(1,3,0,2)+tuple(range(4,n));g=(1,2)
 def geom(x):
  a,b=[x.index(y)for y in g];d=abs(a-b);return min(d,n-d) if cycle else d
 def nbr(x):
  for a,b in E:
   q=list(x);q[a],q[b]=q[b],q[a];yield tuple(q)
 # 3-swap budget, record all first swaps that admit a target within it.
 reach=set(A)
 for _ in range(2):reach.update(q for x in tuple(reach) for q in nbr(x))
 shortest=[q for q in nbr(p) if q in reach]
 jit=[q for q in shortest if geom(q)<geom(p)]
 assert shortest
 if n>=5 and not cycle or n>=6 and cycle:assert not jit
 return dict(n=n,cycle=cycle,reachable_target_with_three=True,within_three_first_swaps=len(shortest),jit_first_swaps=len(jit))
out=[check(n,c)for c in (False,True)for n in range(5 if not c else 6,16)]
json.dump(out,open('path_cycle.json','w'),indent=2)
print(out)
