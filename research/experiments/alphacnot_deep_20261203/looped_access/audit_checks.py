"""Independent recurrence consistency, monotonicity and brute-force tiny DAG check."""
import json,sys,numpy as np
from pathlib import Path
from functools import lru_cache
P=Path(sys.argv[1]);out={}
for f in sorted(P.glob('ck*_audit.npz')):
 z=np.load(f,allow_pickle=False);d=z['d'];T=z['T'];v=z['vbudget'];ch=z['depth_choice'];vs=z['vs'];logits=z['logits'];s=z['states'];p=np.exp(logits.astype('d')-logits.max(-1,keepdims=True));p/=p.sum(-1,keepdims=True)
 assert len(set(s.tolist()))==20160
 assert np.max(np.abs(d[T]-d[:,None]))<=1
 assert np.all(d[0]==0) and np.all(np.min(d[T[1:]],1)==d[1:]-1)
 assert np.all(v[:,1:]+1e-12>=v[:,:-1]) and np.all(v>=0) and np.all(v<=1+1e-12)
 assert np.all(vs[:,:,1:]>=vs[:,:,:-1]-1e-12)
 for L in range(1,17):
  eligible=L*d<v.shape[1];assert np.all(v[np.flatnonzero(eligible),L*d[eligible]]+1e-12>=vs[L-1,eligible,0])
 # Recursive exact exhaustive choice of depth on a few shallow states, no vectorized recurrence reliance.
 @lru_cache(None)
 def brute(i,b):
  if d[i]==0:return 1.
  if b<=0:return 0.
  return max(sum(p[l-1,i,a]*brute(int(j),b-l) for a,j in enumerate(T[i]) if d[j]==d[i]-1) for l in range(1,min(16,b)+1))
 ids=np.flatnonzero(d==2)[::max(1,sum(d==2)//8)][:8]
 maxerr=max(abs(brute(int(i),b)-v[i,b]) for i in ids for b in (2,4,8));assert maxerr<1e-12,maxerr
 out[f.name]=dict(n=len(d),maxd=int(d.max()),brute_max_error=maxerr,depth_budget_monotone=True,fixed_depth_lower_bound=True)
(P/'audit_checked.json').write_text(json.dumps(out,indent=2));print(out)
