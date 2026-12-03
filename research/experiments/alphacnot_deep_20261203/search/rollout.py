"""No distance or shortest DAG used for search; scores only after verification."""
from audit import *
import itertools
def rollout(w,gold,mode,arm,n=50):
 rng=np.random.default_rng(20261203);R=len(gold);G0=len(gold)*n
 if arm=='greedy':n=1
 roots=np.repeat(gold,n);cur=roots.copy();seq=np.full((len(roots),16),-1,dtype=np.int8);active=np.ones(len(cur),bool);logical=0;actual=0;cache={}
 pre=int(arm[-1]) if arm.startswith('prefix') else 0
 if pre:
  if pre==2:
   # A random ordering of the finite pair space: distinct within a root.
   pairs=np.array(list(itertools.product(range(G),repeat=2)),dtype=int);pref=np.concatenate([pairs[rng.permutation(len(pairs))[:n]] for j in range(R)])
  else:pref=rng.integers(G,size=(len(roots),pre))
 def logits(s):
  nonlocal logical,actual
  logical+=len(s)
  unique=np.unique(s);todo=np.array([v for v in unique if int(v) not in cache],dtype=np.uint32)
  if len(todo):
   o=a.forward(w,todo);actual+=len(todo)
   for v,z in zip(todo,o): cache[int(v)]=z
  return np.array([cache[int(v)] for v in s])
 hist=np.full((len(roots),17),-1,np.int64);hist[:,0]=cur
 for t in range(16):
  ids=np.flatnonzero(active)
  if not len(ids):break
  s=cur[ids];nn=a.moves(s)
  if t<pre:acts=pref[ids,t]
  elif arm in ('greedy','prefix1','prefix2','prefix3'):acts=logits(s).argmax(1)
  else:
   temp=float(arm[1:]);p=psoft(logits(s),temp);acts=(np.cumsum(p,axis=1)<rng.random((len(ids),1))).sum(1);acts=np.minimum(acts,G-1)
  seq[ids,t]=acts;z=nn[np.arange(len(ids)),acts];cur[ids]=z;hist[ids,t+1]=z;active[ids]=z!=ROOT
  repeat=(hist[ids,:t+1]==z[:,None]).any(1);active[ids[repeat]]=False
 lengths=(seq>=0).sum(1);solved=cur==ROOT
 # Replay independently over each successful circuit's 32 input assignments.
 for i in np.flatnonzero(solved):a.verify(roots[i],list(map(int,seq[i,:lengths[i]])))
 # only now use exact distances
 costs=np.where(solved,lengths,99).reshape(R,n);best=costs.min(axis=1);optimal=best==a.dist[gold];rows=[]
 for i in range(R):
  sl=slice(i*n,(i+1)*n);rows.append(dict(gold=i,best=int(best[i]),optimal=bool(optimal[i]),solved=int(solved[sl].sum()),lengths=costs[i].tolist(),paths=seq[sl].tolist()))
 return dict(arm=arm,mode=mode,rollouts_per_root=n,logical_policy_calls=logical,unique_policy_calls=actual,optimal=int(optimal.sum()),solved=int((best<99).sum()),mean_excess_solved_only=float((best[best<99]-a.dist[gold][best<99]).mean()),rows=rows)
def main():
 t0=time.time();gold=a.U[:100];result=[]
 for mode in ('inf','mix'):
  w,meta=a.b.read_checkpoint(a.R/f'trained_models/Card_5/identity-{mode}/alphacnot_5ALL_id.pkl',5)
  for arm in ('greedy','prefix1','prefix2','prefix3','T1','T4','T8'):
   t=time.time();r=rollout(w['pi'],gold,mode,arm);r['wall']=time.time()-t;result.append(r);print({k:v for k,v in r.items() if k!='rows'},flush=True)
   with gzip.open(P/'rollout_results.json.gz','wt') as f:json.dump(dict(source_sha256=hashfile(__file__),results=result,wall=time.time()-t0),f)
if __name__=='__main__':main()
