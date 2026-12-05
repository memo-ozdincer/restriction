"""Independent dense certificate checker. Gate end sets are built by explicit
monotone adjacent SWAP BFS, not the generator's meeting-cut construction."""
import itertools as it,sys,json,numpy as np
from functools import lru_cache
def verify(row):
 n,C,D,S,anch=[row[k] for k in ('n','C','D','S','anchored')];INF=D+1
 ps=list(it.permutations(range(n)));idx={p:i for i,p in enumerate(ps)};N=len(ps)
 cert=np.full((len(row['profiles']),N),INF,dtype=np.int16)
 for j,prof in enumerate(row['profiles']):
  for p,c in prof:assert -S<=c<=D;cert[j,p]=c
 assert np.all(cert.min(1)<=0)
 init=np.full(N,INF,dtype=np.int16);init[0]=0
 assert np.any(np.all(cert>=init,axis=1))
 @lru_cache(None)
 def pair_ends(p,a):
  pos=p.index(a);pos2=p.index(a+1)
  if abs(pos-pos2)==1:return 0,(p,)
  l,r=sorted((pos,pos2));op=[]
  for k in (l,r-1):
   q=list(p);q[k],q[k+1]=q[k+1],q[k]
   g,ends=pair_ends(tuple(q),a);op.extend(ends)
  return abs(pos-pos2)-1,tuple(set(op))
 @lru_cache(None)
 def unary(p,a):
  x=0 if a==0 else n-1;at=p.index(x);target=x;g=abs(at-target);q=list(p)
  for k in range(g):
   u=at+(1 if target>at else -1)
   q[at],q[u]=q[u],q[at];at=u
  return g,(tuple(q),)
 checked=0
 for v in cert:
  for a in range(n-1+2*anch):
   out=np.full(N,INF,dtype=np.int16)
   for j in np.flatnonzero(v<INF):
    cost,ends=pair_ends(ps[j],a) if a<n-1 else unary(ps[j],a-(n-1));cost+=int(v[j])
    if cost>D:continue
    for p in ends:out[idx[p]]=min(out[idx[p]],cost)
   assert out.min()<=0 and np.any(np.all(cert>=out,axis=1)),('gate',a)
   checked+=1
  for a in range(n-1):
   out=np.full(N,INF,dtype=np.int16)
   for j in np.flatnonzero(v<INF):
    q=list(ps[j]);x=q.index(a);y=q.index(a+1);q[x],q[y]=q[y],q[x]
    out[idx[tuple(q)]]=max(-S,int(v[j])-C)
   assert np.any(np.all(cert>=out,axis=1)),('reference',a)
   checked+=1
 return dict(n=n,C=C,anchored=anch,profiles=len(cert),checked=checked)
if __name__=='__main__':
 for path in sys.argv[1:]:
  for r in map(json.loads,open(path)):
   if r['status']=='closed':print(json.dumps(verify(r)),flush=True)
