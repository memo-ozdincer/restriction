"""Finite exact reversible Boolean transformations, no mathematical guidance."""
from collections import deque
from itertools import permutations
import numpy as np

def gates(kind):
 if kind=='linear4':return [(i,j) for i in range(4) for j in range(4) if i!=j]
 return [(i,0) for i in range(3)]+[(i,1<<j) for i in range(3) for j in range(3) if i!=j]+[(i,7^(1<<i)) for i in range(3)]

def root(kind):return (1,2,4,8) if kind=='linear4' else tuple(range(8))
def step(kind,s,g):
 if kind=='linear4':
  i,j=g;q=list(s);q[i]^=q[j];return tuple(q)
 i,c=g
 return tuple(x^(1<<i) if x&c==c else x for x in s)

def replay(kind,s,path):
 # Independent scalar interpretation on all inputs, rather than graph index.
 if kind=='linear4':
  values=[[sum((mask>>j&1)*(x>>j&1) for j in range(4))%2 for mask in s] for x in range(16)]
  for a in path:
   i,j=gates(kind)[a]
   for v in values:v[i]=(v[i]+v[j])%2
  return tuple(sum(values[1<<j][i]<<j for j in range(4)) for i in range(4))
 vals=[list((x>>j)&1 for j in range(3)) for x in s]
 for a in path:
  i,c=gates(kind)[a]; cs=[j for j in range(3) if c>>j&1]
  for v in vals:
   if all(v[j]==1 for j in cs):v[i]=1-v[i]
 return tuple(sum(y<<j for j,y in enumerate(v)) for v in vals)

def graph(kind):
 st=[root(kind)];ids={st[0]:0};dist=[0];tr=[]
 gs=gates(kind)
 for i,s in enumerate(st):
  row=[]
  for g in gs:
   t=step(kind,s,g);j=ids.get(t)
   if j is None:j=len(st);ids[t]=j;st.append(t);dist.append(dist[i]+1)
   row.append(j)
  tr.append(row)
 T=np.array(tr,np.int32);d=np.array(dist,np.int16)
 assert len(st)==(20160 if kind=='linear4' else 40320)
 for a in range(len(gs)):assert np.array_equal(T[T[:,a],a],np.arange(len(st)))
 arr=np.array(st);F=np.eye(16 if kind=='linear4' else 8,dtype=np.float32)[arr].reshape(len(st),-1)
 return st,T,d,F

def canon(kind,s):
 n=4 if kind=='linear4' else 3
 def transform(x,p):return sum(((x>>j)&1)<<p[j] for j in range(n))
 out=[]
 for p in permutations(range(n)):
  if kind=='linear4':
   q=[None]*4
   for i,v in enumerate(s):q[p[i]]=transform(v,p)
  else:
   q=[None]*8
   for x,v in enumerate(s):q[transform(x,p)]=transform(v,p)
  out.append(tuple(q))
 return min(out)
