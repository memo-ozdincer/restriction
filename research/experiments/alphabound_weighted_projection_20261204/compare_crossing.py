"""Classical pair-cover lower bounds for each initial projection crossing obligation."""
import json,itertools as it,time
from scipy.optimize import linprog,milp,Bounds,LinearConstraint
from scipy.sparse import csc_matrix
import numpy as np
from run import OLD
sc=json.load(open(OLD/'scale.json'))
out=[]
for r in sc['circuits']:
 n=int(r['name'].split('n')[-1]); p=list(it.combinations(range(n),2));ids={e:i for i,e in enumerate(p)}
 obligations=sorted({(ids[a,c],ids[c,b]) for a,b in map(sorted,r['interactions']) for c in range(a+1,b)})
 a=csc_matrix((np.ones(len(obligations)*2),(np.repeat(np.arange(len(obligations)),2),np.array(obligations).reshape(-1))),shape=(len(obligations),len(p)))
 t=time.perf_counter()
 lp=linprog(np.ones(len(p)),A_ub=-a,b_ub=-np.ones(len(obligations)),bounds=(0,1),method='highs')
 mt=time.perf_counter()
 mi=milp(np.ones(len(p)),integrality=np.ones(len(p)),bounds=Bounds(0,1),constraints=LinearConstraint(a,1,np.inf))
 assert lp.success and mi.success
 print(r['name'],lp.fun,mi.fun,flush=True)
 out.append(dict(name=r['name'],lp=lp.fun,integer=mi.fun,lp_seconds=mt-t,milp_seconds=time.perf_counter()-mt))
open('crossing.json','w').write(json.dumps(out,indent=1)+'\n')
