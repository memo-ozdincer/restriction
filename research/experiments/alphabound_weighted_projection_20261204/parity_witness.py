import json, time
from pathlib import Path
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import coo_matrix
from temporal import graph
from run import OLD
out=[]
for r in json.load(open(OLD/'scale.json'))['circuits']:
 n=int(r['name'].split('n')[-1]);ns,es=graph(n,r['interactions']);k=len(ns); m=len(es)
 rr=[];cc=[];vv=[];bb=[]
 for j,(u,v,s,*_) in enumerate(es):
  # xu,xv binary and te>=1 iff xor differs from signed target s.
  forms=[(1,-1,0),(-1,1,0)] if s==0 else [(1,1,1),(-1,-1,-1)]
  for a,b,c in forms:
    i=len(bb);rr+= [i,i,i];cc += [u,v,k+j];vv += [a,b,-1];bb.append(c)
 A=coo_matrix((vv,(rr,cc)),shape=(len(bb),k+m)).tocsc()
 upper=np.ones(k+m);upper[0]=0
 t=time.perf_counter()
 res=milp(np.array([0]*k+[1]*m),integrality=np.array([1]*k+[0]*m),
          bounds=Bounds(np.zeros(k+m),upper),constraints=LinearConstraint(A,-np.inf,np.array(bb)),
          options={'time_limit':30})
 elapsed=time.perf_counter()-t
 x=None;cost=None
 if res.x is not None:
  x=np.rint(res.x[:k]).astype(int)
  assert np.max(abs(x-res.x[:k]))<1e-5
  cost=int(sum((x[u]^x[v])!=s for u,v,s,*_ in es))
  assert abs(cost-res.fun)<1e-5
  x=x.tolist()
 o=dict(name=r['name'],nodes=k,edges=m,cost=cost,elapsed=elapsed,reported_gap=getattr(res,'mip_gap',None),reported_dual_bound=getattr(res,'mip_dual_bound',None),status=int(res.status),assignment=x)
 out.append(o);print({x:y for x,y in o.items() if x!='assignment'},flush=True)
Path('parity_witness.json').write_text(json.dumps(out,indent=1)+'\n')
