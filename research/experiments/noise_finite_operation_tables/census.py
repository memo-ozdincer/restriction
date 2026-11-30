import argparse, concurrent.futures,subprocess,sys
from pathlib import Path
import numpy as np
import run
orig=run.table
def new_tables():
 old={orig(i)[0].tobytes() for i in range(108)};out=[]
 for j in range(16):
  t=np.array([(j>>i)&1 for i in range(4)]).reshape(2,2)
  if t.tobytes() not in old:out.append((t,'binary-census'));old.add(t.tobytes())
 for C in (3,4):
  rng=np.random.default_rng(820000+C);n=0
  while n<2:
   t=rng.integers(C,size=(C,C))
   if t.tobytes() not in old:out.append((t,'iid-supplement'));old.add(t.tobytes());n+=1
 return out
NEW=new_tables()
def table(i):return orig(i) if i<108 else NEW[i-108]
run.table=table
def one(j):
 i,s,m=j;p=Path('results')/f'{i:03d}-{s}-{m}-h16.json';subprocess.run([sys.executable,'census.py','--table',str(i),'--seed',str(s),'--mode',m,'--out',str(p)],check=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--table',type=int);p.add_argument('--seed',type=int);p.add_argument('--mode');p.add_argument('--out');a=p.parse_args()
 if a.table is not None:
  a.width=16;a.updates=3000;a.prefix=1800;run.run(a)
 else:
  assert len(NEW)==12;Path('results').mkdir(exist_ok=True)
  with concurrent.futures.ThreadPoolExecutor(max_workers=96) as e:list(e.map(one,[(i,s,m) for i in range(108,108+len(NEW)) for s in (42,43) for m in run.MODES]))
