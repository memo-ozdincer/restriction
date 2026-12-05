import json,time
from parallel import run
for n in (5,6,7,8):
 for cycle in (False,True):
  E=[(i,i+1)for i in range(n-1)]+([(0,n-1)]if cycle else [])
  s=time.monotonic();r=run(n,E);r.update(cycle=cycle,seconds=time.monotonic()-s)
  print(json.dumps(r),flush=True)
