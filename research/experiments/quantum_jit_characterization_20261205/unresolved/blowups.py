"""Explore twin blowups of locally exceptional P4/C5; any output is exact radius2 witness."""
import itertools as it,json
from local_radius import radius
for k,E in [(4,[(0,1),(1,2),(2,3)]),(5,[(i,(i+1)%5)for i in range(5)])]:
 for sizes in [(2,)*k,(3,)*k]+[tuple(2 if j==i else 1 for j in range(k))for i in range(k)]+[tuple(2 if j in (0,i) else 1 for j in range(k))for i in range(1,k)]:
  # uniform true/false twins; mixed singleton doubles unnecessary here
  for true in (False,True):
   labels=[i for i,s in enumerate(sizes)for _ in range(s)]
   e0={tuple(sorted(e))for e in E}
   edge=[(i,j)for i,j in it.combinations(range(len(labels)),2)if tuple(sorted((labels[i],labels[j])))in e0 or true and labels[i]==labels[j]]
   r=radius(edge,len(labels),2)
   print(json.dumps(dict(base=k,sizes=sizes,true_twins=true,**r)),flush=True)
