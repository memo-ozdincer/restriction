"""Frozen AlphaCNOT shortest-DAG probability + non-oracle fixed-rollout search."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time,json,hashlib,math,gzip
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent; S=P.parent.parent/'standard_discovery_20261203/circuits';sys.path.insert(0,str(S));import alpha5_access as a
N=a.N;G=a.G;ROOT=a.ROOT
def psoft(logits,T):
 z=logits.astype(np.float64)/T;z=np.exp(z-z.max(1,keepdims=True));return z/z.sum(1,keepdims=True)
def hashfile(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def dp(p,T,d,good,base=None,k=0):
 v=np.zeros(len(T),float) if base is None else base.copy()
 v[0]=1
 if base is not None:
  for _ in range(k):
   v=(p*v[T]*good).sum(1);v[0]=1
 else:
  for dd in range(1,int(d.max())+1):
   ids=np.flatnonzero(d==dd);v[ids]=(p[ids]*v[T[ids]]*good[ids]).sum(1)
 return v
def main():
 t=time.time();U=a.U;prev=json.load(open(S/'alpha5_access.json'));assert hashfile('/tmp/alpha5_dist.bin')==prev['distance_sha256'];assert hashlib.sha256(U.tobytes()).hexdigest()==prev['union_sha256']
 gold=U[:100];states=U[np.argsort(a.dist[U],kind='stable')];assert states[0]==ROOT;lookup={int(s):i for i,s in enumerate(states)};gd=np.array([lookup[int(x)] for x in gold]);d=a.dist[states].astype(int)
 ns=a.moves(states);good=a.dist[ns]==d[:,None]-1;T=np.array([[lookup.get(int(z),i) for z in nn] for i,nn in enumerate(ns)]);assert np.array_equal(good,d[T]==d[:,None]-1)
 result=dict(source_sha256=hashfile(__file__),model={},distance_hash=prev['distance_sha256'],union_hash=prev['union_sha256'],seed=20261203)
 for mode in ('inf','mix'):
  w,meta=a.b.read_checkpoint(a.R/f'trained_models/Card_5/identity-{mode}/alphacnot_5ALL_id.pkl',5)
  logits=a.forward(w['pi'],states);uni=np.full_like(logits,1/G,dtype=np.float64);native=psoft(logits,1);q={}
  for temp in [1,2,4,8,16]:q[f'T{temp}']=dp(psoft(logits,temp),T,d,good)
  q['uniform']=dp(uni,T,d,good)
  for k in [1,2,3]:q[f'uniform_prefix{k}']=dp(uni,T,d,good,q['T1'],k)
  gre=np.eye(G)[logits.argmax(1)];q['greedy']=dp(gre,T,d,good)
  for k in [1,2,3]:q[f'uniform_prefix{k}_greedy']=dp(uni,T,d,good,q['greedy'],k)
  assert np.max(np.abs(q['T1'][gd]-np.array([r['native'][0] for r in prev['models'][mode]['rows']])))<1e-4
  r=dict(model=meta,rows=[dict(gold=j,dist=int(d[i]),**{k:float(v[i]) for k,v in q.items()}) for j,i in enumerate(gd)],means={k:float(v[gd].mean()) for k,v in q.items()},mass_1e3={k:int((v[gd]>.001).sum()) for k,v in q.items()})
  result['model'][mode]=r;print(mode,r['means'],flush=True)
 result['wall']=time.time()-t;(P/'dag_results.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
