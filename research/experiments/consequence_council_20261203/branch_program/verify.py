"""Independent scalar branching-program interpreter and reward/trajectory audit."""
from pathlib import Path
import json,numpy as np
root=Path(__file__).resolve().parent
count=trials=0;summary={}
for d in sorted(root.iterdir()):
 if not (d/'report.json').exists():continue
 r=json.load(open(d/'report.json'));table=r['table'];z=np.load(d/'eval.npz');train=np.load(d/'training.npz')
 def calc(ids,nxt,ins,start,state,T):
  out=[]
  for i in range(len(ids)):
   a=int(start[i]);s=int(state[i]);p=[(a,s)]
   for _ in range(T):s=table[int(ins[i,a])][s];a=int(nxt[i,a,s]);p.append((a,s))
   out.append(p)
  return np.array(out)
 re={}
 for key,m in r['eval'].items():
  n,T=map(int,key.split('_'));ys=[];ps=[]
  for j in range(2):
   k=f'{n}_{T}_{j}_';v=calc(*(z[k+q] for q in ('ids','nxt','ins','start','state')),T)
   assert np.array_equal(v,z[k+'path'])
   y=v[:,-1,0]*4+v[:,-1,1];p=z[k+'pred'];ys.append(y);ps.append(p);count+=v.size
  changed=ys[0]!=ys[1];good=[p==y for p,y in zip(ps,ys)]
  assert m==dict(first=int(good[0].sum()),second=int(good[1].sum()),changed=int(changed.sum()),both_changed=int((good[0]&good[1]&changed).sum()),n=len(ys[0]))
 for k in train.files:
  if not k.endswith('_path'):continue
  p=k[:-5];v=calc(*(train[p+'_'+q] for q in ('ids','nxt','ins','start','state')),3);assert np.array_equal(v,train[k]);count+=v.size
  if r['objective']=='rl':
   y=v[:,-1,0]*4+v[:,-1,1];act=train[p+'_action'];rw=train[p+'_reward'];assert np.array_equal(act==y[:,None],rw);trials+=rw.size
 q=z['4_3_0_trace'];y=z['4_3_0_path'][:,1:];rows=train['rows'];re['joint_per_tick']=(q==y).all(-1).sum(0).tolist();re['address_per_tick']=(q[:,:,0]==y[:,:,0]).sum(0).tolist();re['state_per_tick']=(q[:,:,1]==y[:,:,1]).sum(0).tolist();re['expected_first100']=float(rows[:100,1].mean());re['expected_last100']=float(rows[-100:,1].mean());summary[d.name]=re
out=dict(path_entries_verified=count,archived_reward_samples_verified=trials,arms=summary);(root/'verified.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
