"""Descriptive original-path moment comparison only; no counterfactual evaluated."""
import sys,hashlib,json
from pathlib import Path
import numpy as np
prior=Path('/scratch/memoozd/rrl/frontier-tac1a-20261203');sys.path.insert(0,str(prior/'source'))
import base_train as bt
bt.LR=4e-5*3
bank=np.load(prior/'results/bank.npz');X=np.load(prior/'source/train.npz')['states']
ref=dict(np.load(prior/'source/failure/initial.npz'))
def h(w):
 z=hashlib.sha256()
 for k,x in sorted(w.items()):z.update(k.encode());z.update(x.tobytes())
 return z.hexdigest()
def replay(j):
 w={k:x.copy() for k,x in ref.items()};m={k:np.zeros_like(x) for k,x in ref.items()};v={k:np.zeros_like(x) for k,x in ref.items()}
 for i in range(12):
  u=bank[f'rows_{i}'];ccs=bank[f'counts_{i}'][j];rows=np.union1d(np.union1d(u,bank['kl_rows']),bank['replay_rows']);p=bt.prob(bt.logits(w,X[rows])).astype('f')
  cc=np.zeros_like(p);cc[np.searchsorted(rows,u)]=ccs;g=bt.backward(w,X[rows],p*cc.sum(1,keepdims=True)-cc)
  bt.adam(w,g,m,v,i+1)
 return w,m,v
x=replay(0);y=replay(1);orig=json.load(open('results/replay.json'))
def dot(a,b):return float(sum(np.sum(x.astype('d')*b[k].astype('d')) for k,x in a.items()))
out={}
for k,p,q in zip(('w','m','v'),x,y):
 name={'w':'pre_hash','m':'pre_m_hash','v':'pre_v_hash'}[k]
 assert h(p)==orig['positive'][name] and h(q)==orig['signed'][name]
 a,b,c=dot(p,p)**.5,dot(q,q)**.5,dot(p,q)
 out[k]=dict(pos_norm=a,signed_norm=b,dot=c,cosine=c/(a*b))
print(json.dumps(out,indent=2))
