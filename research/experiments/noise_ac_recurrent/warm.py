import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np,json,time,multiprocessing as mp,copy
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from graph import *
import run
b=run.b
def prefix(s):
 p=run.Policy(s)
 with np.load(Path('historical')/f'seed{s}-ordinary.npz') as z:p.w=[z[f'w{i}'] for i in range(4)]+[np.zeros((32,32),'f')]
 p.m=[np.zeros_like(v) for v in p.w];p.v=[np.zeros_like(v) for v in p.w];p.n=0
 old=b.Policy(s);old.w=p.w[:4]
 for j in range(0,len(b.ST),8192):
  ids=np.arange(j,min(j+8192,len(b.ST)));assert np.array_equal(p.forward(ids),old.probs(ids))
 p.save(Path('warm_results')/f'{s}-fork.npz');e=run.exact(p);(Path('warm_results')/f'{s}-prefix.json').write_text(json.dumps(dict(seed=s,frozen=e,fork=p.digest(),exact_mlp_state_probability_equality=True)))
 return s,p,p.digest()
def worker(r):
 s,p,fork,mode,sigma,ticks=r;run.TICKS=ticks;q=copy.deepcopy(p);assert q.digest()==fork;t=time.time();z=run.phase(q,s,1500,2400,sigma);q.save(Path('warm_results')/f'{s}-{mode}.npz');z['eval']=run.exact(q);z.update(seed=s,mode=mode,fork=fork,ticks=ticks,seconds=time.time()-t,final_digest=q.digest());(Path('warm_results')/f'{s}-{mode}.json').write_text(json.dumps(z));print(s,mode,z['seconds'],flush=True)
if __name__=='__main__':
 Path('warm_results').mkdir(exist_ok=True);b.CAP=11;b.ST,b.T,b.L=graph(11);b.BANK,b.D,b.LOW=make_bank(b.ST,b.T,b.L,11);b.F=b.encode(b.ST)
 with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as e:r=list(e.map(prefix,(42,43,44,45)))
 js=[(*x,m,s,t) for x in r for m,s,t in [('ordinary',0,3),('noise10',.1,3),('noise30',.3,3),('mlp',0,1)]]
 with ProcessPoolExecutor(16,mp_context=mp.get_context('fork')) as e:list(e.map(worker,js))
