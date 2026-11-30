import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import json,hashlib,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import train as b
P=Path(__file__).parent/'results'
def policy(seed,path):
 p=b.Policy(seed)
 with np.load(path) as z:p.w=[z[f'w{i}'] for i in range(4)]
 return p

def worker(seed):
 p=policy(seed,P/f'seed{seed}-common.npz');rng=np.random.default_rng(seed+417002);rows=[];source_calls=0
 for task in b.BANK:
  if task['split']!='train':continue
  root=task['root'];roots=np.full(32,root,np.int32)
  q=b.rollout([p],roots,roots.copy(),[[]]*32,64,rng);source_calls+=q['calls']
  fail=np.flatnonzero(~q['won']);selected=rng.choice(fail,min(8,len(fail)),replace=False)
  for j in selected:
   dep=int(rng.integers(1,64));state=int(q['S'][dep,j]);pr=q['AC'][:dep,j].tolist()
   full=q['AC'][:,j].tolist();assert b.replay(b.ST[root],full,11)==b.ST[q['state'][j]]
   assert b.length(b.ST[q['state'][j]])!=2 and b.replay(b.ST[root],pr,11)==b.ST[state]
   rows.append(dict(root=root,label=task['label'],state=state,depth=dep,prefix=pr,failed_path=full,eval={}))
 arms=[('first','common'),('repeat','common')]+[(a+'-'+stage,a+'-switch' if stage=='switch' else a+'-then-ordinary') for a in ['ordinary','branch','branch-full-norm','adaptive','adaptive-full-norm'] for stage in ('switch','final')]
 for arm,filename in arms:
  p=policy(seed,P/f'seed{seed}-{filename}.npz')
  rng=np.random.default_rng(seed+(123456 if arm=='first' else 654321))
  for start in range(0,len(rows),8):
   group=rows[start:start+8]
   roots=np.repeat([r['root'] for r in group],32).astype(np.int32);starts=np.repeat([r['state'] for r in group],32).astype(np.int32);prefixes=[r['prefix'] for r in group for _ in range(32)]
   q=b.rollout([p],roots,starts,prefixes,64,rng)
   for gi,r in enumerate(group):
    sl=slice(gi*32,(gi+1)*32);win=int(q['won'][sl].sum());calls=int((q['S'][:,sl]>=0).sum());state=r['root'];ss=[]
    for action in r['prefix']:
     ss.append(state);state=int(b.T[state,action])
    assert state==r['state']
    probs=p.probs(np.asarray(ss,np.int32));pr=probs[np.arange(len(ss)),np.asarray(r['prefix'])]
    nll=float(-np.log(np.maximum(pr,1e-30)).mean())
    r['eval'][arm]=dict(wins=win,calls=calls,prefix_nll=nll)
 print('fixed bank',seed,len(rows),source_calls,flush=True)
 (P/f'fixed_bank_seed{seed}.json').write_text(json.dumps(dict(seed=seed,source_calls=source_calls,rows=rows)))
def main():
 b.CAP=11;b.ST,b.T,b.L=b.graph(b.CAP);b.BANK,b.D,b.LOW=b.make_bank(b.ST,b.T,b.L,b.CAP);b.F=b.encode(b.ST)
 assert hashlib.sha256(b.T.tobytes()).hexdigest()==json.loads((P/'bank.json').read_text())['transition_sha256']
 import multiprocessing as mp
 with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as p:list(p.map(worker,range(42,46)))
if __name__=='__main__':main()
