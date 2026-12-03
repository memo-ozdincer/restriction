"""Independent exact finite NAND-synthesis baseline; fixed 16 gate budget."""
import json,time,threading
from pathlib import Path
from pysat.solvers import Glucose4
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
import numpy as np
G=16;N=6;X=16
def solve(task):
 p=IDPool();f=[]
 def var(*x):return p.id(x)
 def one(xs):f.extend(CardEnc.equals(xs,1,vpool=p,encoding=EncType.seqcounter).clauses)
 for i in range(N):
  for x in range(X):
   v=int(i==1 or (i>=2 and ((x>>(i-2))&1)))
   f.append([var('v',i,x) if v else -var('v',i,x)])
 for g in range(G):
  k=N+g
  for j in range(2):
   ss=[var('s',g,j,a) for a in range(k)];one(ss)
   for a,s in enumerate(ss):
    for x in range(X):
     v,u=var('v',a,x),var('in',g,j,x)
     f.extend([[-s,-v,u],[-s,v,-u]])
  for x in range(X):
   a,b,z=[var('in',g,j,x) for j in range(2)]+[var('v',k,x)]
   f.extend([[-a,-b,-z],[a,z],[b,z]])
 ss=[var('o',a) for a in range(N+G)];one(ss)
 for a,s in enumerate(ss):
  for x in range(X):f.append([-s,var('v',a,x) if (task['target']>>x)&1 else -var('v',a,x)])
 t=time.time()
 with Glucose4(bootstrap_with=f) as s:
  timer=threading.Timer(3,s.interrupt);timer.start()
  try:ans=s.solve_limited(expect_interrupt=True)
  finally:timer.cancel();s.clear_interrupt()
  elapsed=time.time()-t
  if ans:
   m=set(s.get_model());edges=[[next(a for a in range(N+g) if var('s',g,j,a) in m) for j in range(2)] for g in range(G)];o=next(a for a in range(N+G) if var('o',a) in m)
   v=[0,65535]+[sum(((r>>i)&1)<<r for r in range(X)) for i in range(4)]
   for a,b in edges:v.append(65535^(v[a]&v[b]))
   assert v[o]==task['target']
  else:edges=o=None
 return dict(name=task['name'],target=task['target'],sat=ans,seconds=elapsed,edges=edges,out=o,vars=p.top,clauses=len(f))
if __name__=='__main__':
 # independent eligibility criterion agrees with run.py: provided target and known NAND upper.
 import sys
 from concurrent.futures import ProcessPoolExecutor
 p=json.load(open(sys.argv[1]))['tasks']
 with ProcessPoolExecutor(max_workers=8) as ex: results=list(ex.map(solve,p))
 Path(sys.argv[2]).write_text(json.dumps(results,indent=2)+'\n')
 print('SAT',sum(r['sat'] is True for r in results),'/',len(results),'timeouts',sum(r['sat'] is None for r in results),'sum seconds',sum(r['seconds'] for r in results))
