"""Exact descriptive portfolio audit of existing raw; no model evaluation/training."""
import itertools,json,sys
from pathlib import Path
import numpy as np
p=Path(sys.argv[1]);s=json.loads((p/'summary.json').read_text())['runs'];q={k:np.asarray(v['per_root_q']) for k,v in s.items()}
def audit(keys):
 x=np.stack([q[k] for k in keys]);n=len(keys)
 return dict(n=n,train_proposals=n*327680,union=float(np.mean(1-np.prod(1-x,axis=0))),best_repeated=float(max(np.mean(1-(1-y)**n) for y in x)),oracle_max=float(np.max(x,axis=0).mean()),q90=int(np.sum(np.max(x,axis=0)>=.9)))
out={'all12':audit(list(q))}
for seed in (812603,947221):out[str(seed)]=audit([k for k in q if s[k]['seed']==seed])
for mode in sorted({v['mode'] for v in s.values()}):out[mode]=audit([k for k in q if s[k]['mode']==mode])
pairs={}
for a,b in itertools.combinations(q,2):
 same=s[a]['mode']==s[b]['mode'];sd=s[a]['seed']==s[b]['seed'];key='same_optimizer' if same else 'mixed_same_seed' if sd else 'mixed_cross_seed'
 pairs.setdefault(key,[]).append((audit([a,b])['union'],a,b))
out['pairs']={k:dict(n=len(v),mean=float(np.mean([x[0] for x in v])),best=max(v)) for k,v in pairs.items()}
out['root13609']={}
for k in q:
 a=np.load(p/'results'/k/'raw.npz');lst=[]
 for i,j in np.argwhere(a['roots']==13609):
  h=a['valid'][i,j]&a['success'][i,j]
  if h.any():lst.append(dict(update=int(i)+1,group=int(j),hits=int(h.sum()),first_path=a['actions'][i,j,np.flatnonzero(h)[0]].tolist()))
 out['root13609'][k]=dict(groups=int((a['roots']==13609).sum()),hits=lst)
print(json.dumps(out,indent=2));(p/'portfolio_audit.json').write_text(json.dumps(out,indent=2)+'\n')
