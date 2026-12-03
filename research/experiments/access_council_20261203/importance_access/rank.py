import numpy as np,json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;z=np.load(P.parent/'rl/gate_raw.npz')
res={};raw={}
for n in (4,6):
 a=np.indices([n]*n).reshape(n,-1).T
 y=z[f'{n}_y'];f=z[f'{n}_f'];l=z[f'{n}_logits'][:,1].astype(np.float64)
 ranks=[];upper=[];p=[]
 for i in range(len(y)):
  v=l[i,np.arange(n)[None,:],a].sum(1)
  # same sum order for target row, bitwise equality
  t=l[i,np.arange(n),y[i]].sum()
  ranks.append(int(np.sum(v>t)+1));upper.append(int(np.sum(v>=t)))
  p.append(float(t))
 ranks=np.array(ranks);upper=np.array(upper);m=(y!=np.arange(n)).any(1)
 fr=z[f'{n}-2-failure_reward'].astype(bool);ordr=z[f'{n}-2-ordinary_reward'].astype(bool);t4=z[f'{n}-2-T4_reward'].astype(bool)
 row=dict(n=n,roots=int(m.sum()),rank_min=int(ranks[m].min()),rank_median=float(np.median(ranks[m])),rank_max=int(ranks[m].max()),ties=int((ranks!=upper)[m].sum()),budgets={})
 for k in (16,32,64,128):
  d=dict(topk_lower=int(((upper<=k)&m).sum()),topk_upper=int(((ranks<=k)&m).sum()),failure=int((fr[:,:k].any(1)&m).sum()),ordinary=int((ordr[:,:k].any(1)&m).sum()),T4=int((t4[:,:k].any(1)&m).sum()),failure_above_rank=int((fr[:,:k].any(1)&m&(ranks>k)).sum()))
  if k<=64:d['second_history_failure']=int((fr[:,64:64+k].any(1)&m).sum())
  row['budgets'][str(k)]=d
 success=fr.any(1)&m;idx=np.flatnonzero(success)
 row['actual_hit_ranks']=[dict(root=int(i),rank=int(ranks[i]),tie_upper=int(upper[i]),first=int(np.argmax(fr[i])+1),successes=int(fr[i].sum())) for i in idx]
 print(row,flush=True);res[str(n)]=row;raw[str(n)+'_ranks']=ranks;raw[str(n)+'_upper']=upper
(P/'rank.json').write_text(json.dumps(res,indent=2)+'\n');np.savez_compressed(P/'rank_raw.npz',**raw)
