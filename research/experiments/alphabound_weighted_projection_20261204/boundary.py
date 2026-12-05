import numpy as np,json,itertools as it,time
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import coo_matrix
from temporal import graph

def mk(n):
 ps=list(it.permutations(range(n)));P=np.array(ps);p=list(it.combinations(range(n),2));order=P[:,[a for a,b in p]]<P[:,[b for a,b in p]]
 D=np.count_nonzero(order[:,None,:]!=order[None,:,:],axis=2)
 return P,D
def exact(P,D,g):
 v=np.zeros(len(P),dtype=np.int64)
 for a,b in g[::-1]:
  ok=np.where(abs(P[:,a]-P[:,b])==1)[0]
  v=(D[:,ok]+v[ok]).min(1)
 return int(v[0])
def abstract(n,g):
 ns,es=graph(n,g);k=len(ns);m=len(es);rr=[];cc=[];vv=[];bb=[]
 for j,(u,v,s,*_) in enumerate(es):
  for a,b,c in ([(1,-1,0),(-1,1,0)] if s==0 else [(1,1,1),(-1,-1,-1)]):
   i=len(bb);rr += [i,i,i];cc += [u,v,k+j];vv += [a,b,-1];bb.append(c)
 A=coo_matrix((vv,(rr,cc)),shape=(len(bb),k+m)).tocsc()
 upper=np.ones(k+m);upper[0]=0
 res=milp(np.array([0]*k+[1]*m),integrality=np.array([1]*k+[0]*m),
          bounds=Bounds(np.zeros(k+m),upper),constraints=LinearConstraint(A,-np.inf,np.array(bb)),
          options={'time_limit':2})
 if res.x is None:return None,None
 x=np.rint(res.x[:k]).astype(int);assert np.max(abs(x-res.x[:k]))<1e-5
 return int(sum((x[u]^x[v])!=s for u,v,s,*_ in es)),x.tolist()
rng=np.random.default_rng(20261204);out=[]
for n in (4,5,6):
 P,D=mk(n);ps=list(it.combinations(range(n),2))
 for j in range(80):
  g=[ps[i] for i in rng.integers(len(ps),size=(4,8,12,20)[j%4])]
  a,x=abstract(n,g);b=exact(P,D,g)
  rec=dict(n=n,index=j,g=g,abstract=a,exact=b)
  if a is not None and a<b:
   rec['assignment']=x;out.append(rec);open('boundary.json','w').write(json.dumps(out,indent=1)+'\n')
   print('GAP VERIFIED',rec);raise SystemExit
  out.append(rec)
 open('boundary.json','w').write(json.dumps(out,indent=1)+'\n')
 print(n,'no gap on 80',flush=True)
