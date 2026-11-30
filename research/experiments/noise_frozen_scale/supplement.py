"""All-gate readout and relational/long-depth supplements."""
import argparse,numpy as np
import run
old=run.spec
def spec(kind,n,style,rng):
 if kind=='allgates':
  c,O,data=old('dag',n,style,rng);O=list(range(c.n+1,len(c.ch)))
  def data():
   a=rng.integers(2,size=c.n).tolist();v=a+[0]
   for x,y in c.ch[c.n+1:]:v.append(1-v[x]*v[y])
   return a,[v[i] for i in O]
  return c,O,data
 if kind not in ('relation','closure','cartesian'):return old(kind,n,style,rng)
 if kind=='cartesian':
  c=run.C(2*n);O=[c.and_(i,n+j) for i in range(n) for j in range(n)]
  def data():
   a=rng.integers(2,size=n);b=rng.integers(2,size=n);return np.r_[a,b].tolist(),np.outer(a,b).ravel().tolist()
  return c,O,data
 c=run.C((2 if kind=='relation' else 1)*n*n);A=np.arange(n*n).reshape(n,n).tolist()
 def union(L):
  while len(L)>1:L=[c.or_(L[i],L[i+1]) if i+1<len(L) else L[i] for i in range(0,len(L),2)]
  return L[0]
 if kind=='relation':
  B=np.arange(n*n,2*n*n).reshape(n,n).tolist();O=[union([c.and_(A[i][k],B[k][j]) for k in range(n)]) for i in range(n) for j in range(n)]
  def data():
   a=rng.integers(2,size=(n,n));b=rng.integers(2,size=(n,n));return np.r_[a.ravel(),b.ravel()].tolist(),((a@b)>0).astype(int).ravel().tolist()
 else:
  one=c.neg(c.zero)
  for i in range(n):A[i][i]=one
  for k in range(n):
   A=[[c.or_(A[i][j],c.and_(A[i][k],A[k][j])) for j in range(n)] for i in range(n)]
  O=sum(A,[])
  def data():
   a=(rng.random((n,n))<.12).astype(int);b=np.eye(n,dtype=int)
   # independent graph BFS, no Floyd-Warshall oracle
   for i in range(n):
    q=[i]
    for j in q:
     for k in np.flatnonzero(a[j]):
      if not b[i,k]:b[i,k]=1;q.append(k)
   return a.ravel().tolist(),b.ravel().tolist()
 return c,O,data
run.spec=spec
run.SPECS=[('add',1024,'ripple','none',2),('allgates',100000,'10-16-0','none',4),('allgates',100000,'100-16-0','none',4),('cartesian',16,'pair','none',8),('relation',8,'compose','none',8),('relation',16,'compose','none',8),('closure',8,'floyd','none',8),('closure',16,'floyd','none',8),('closure',32,'floyd','none',4)]
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--spec',type=int,required=True);p.add_argument('--policy',required=True);p.add_argument('--out',required=True);run.main(p.parse_args())
