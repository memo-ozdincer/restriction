import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1'
import numpy as np,itertools,json,hashlib,collections
from pathlib import Path
P=Path(__file__).resolve().parent;SRC=P.parents[2]/'consequence_council_20261203/benchmark/reset';D=np.load(SRC/'train.npz');E=np.load(SRC/'eval.npz')
M=D['states'].reshape(-1,4,4).astype(np.uint8);dist=E['distance'];q=E['base_q'];lookup={int(k):i for i,k in enumerate(D['packed'])};perms=list(itertools.permutations(range(4)))
def key(m):return sum(int(m[i,j])<<(4*i+j) for i in range(4) for j in range(4))
def inv(m):
 x=m.copy();v=np.eye(4,dtype=np.uint8)
 for c in range(4):
  j=c+np.flatnonzero(x[c:,c])[0];x[[c,j]]=x[[j,c]];v[[c,j]]=v[[j,c]]
  for i in np.flatnonzero(x[:,c]):
   if i!=c:x[i]^=x[c];v[i]^=v[c]
 return v
bad=set()
for z in D['forbid']:
 m=M[z];im=inv(m)
 for t in (m,m.T,im,im.T):
  for p in perms:bad.add(lookup[key(t[np.ix_(p,p)])])
easy=np.array([i for i in np.flatnonzero((q>=.99)&((dist==5)|(dist==6))) if i not in bad and i not in set(D['train'])],np.int32)
assert len(easy)>100 and not set(easy)&bad
np.savez_compressed(P/'train.npz',**{k:D[k] for k in D.files},easy=easy,easy_budget=dist[easy].astype(np.int8))
np.savez_compressed(P/'eval.npz',**{k:E[k] for k in E.files},gold=np.array(json.load(open(SRC/'inputs.json'))['gold'],np.int32))
(P/'data.json').write_text(json.dumps(dict(hard=len(D['train']),easy=len(easy),easy_budget=collections.Counter(map(int,dist[easy])),excluded_orbit_states=len(bad),source_train_sha=hashlib.sha256((SRC/'train.npz').read_bytes()).hexdigest(),source_eval_sha=hashlib.sha256((SRC/'eval.npz').read_bytes()).hexdigest(),source_model_sha=hashlib.sha256((SRC/'ordinary/final.npz').read_bytes()).hexdigest(),source_model_path=str(SRC/'ordinary/final.npz')),indent=2))
print('hard',len(D['train']),'easy',len(easy),collections.Counter(dist[easy]),'forbidden orbit states',len(bad))
