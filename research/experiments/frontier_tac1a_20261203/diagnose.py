"""Descriptive paired root and archive diagnostics; no selection/tuning."""
from pathlib import Path
import json,sys,csv
import numpy as np
p=Path(sys.argv[1]);src=Path(sys.argv[2]);R=p/'results';reports={f.parent.name:json.loads(f.read_text()) for f in sorted(R.glob('*/report.json'))}
evald=np.load(src/'eval.npz');ids=evald['test'];train=np.load(src/'train.npz');raw=np.load(src/'failure/raw.npz')
q={k:np.asarray(v['metrics']['160']['test']['per_root_q']) for k,v in reports.items()}
with (p/'paired_roots.csv').open('w') as f:
 wr=csv.writer(f);wr.writerow(['test_root','frozen_native_q',*q])
 for i,r in enumerate(ids):wr.writerow([int(r),reports['signed_anchor_1']['metrics']['0']['test']['per_root_q'][i],*(float(x[i]) for x in q.values())])
sig=q['signed_anchor_1'];ret=json.loads((R/'summary.json').read_text())['floor'];diag={}
for m in ['pos_anchor','rft_anchor']:
 compare=[(run,k,z['test']['mean'],z['all']['mean']) for run,d in reports.items() if run.startswith(m) for k,z in d['metrics'].items() if z['all']['mean']>=ret]
 diag[m]={'best_eligible_any_fixed_checkpoint':max(compare,key=lambda x:x[2]),'q90_rescued':ids[(sig>=.9)&(q[m+'_0.3']<.9)].tolist(),'q90_lost':ids[(sig<.9)&(q[m+'_0.3']>=.9)].tolist()}
# Unique group counts and repeated failure paths across repeated roots over chronology.
allgroups={};dedup={}
for i in range(len(raw['roots'])):
 for j,r in enumerate(raw['roots'][i]):
  root=int(r);valid=raw['valid'][i,j];hit=valid&raw['success'][i,j];fail=valid&~raw['success'][i,j]
  z=allgroups.setdefault(root,[0,0,0,0]);z[0]+=1;z[1]+=int(hit.sum());z[2]+=int(fail.sum());z[3]+=int(hit.any() and fail.any())
  bag=dedup.setdefault(root,set());bag.update(bytes(x) for x in raw['actions'][i,j][fail])
diag.update(group_roots=len(allgroups),repeated_group_roots=sum(x[0]>1 for x in allgroups.values()),valid_fail_repeated_across_groups=sum(x[2]-len(dedup[r]) for r,x in allgroups.items()),valid_fail_count=sum(x[2] for x in allgroups.values()),mixed_groups=sum(x[3] for x in allgroups.values()))
# Root action trajectories on six newly high-q heldout roots. Use original predictor; observe only.
sys.path.insert(0,str(src.resolve()))
import base_train as bt
import evaluate as ev
roots=np.array(diag['rft_anchor']['q90_rescued']);paths={}
for name in ['frozen','signed_anchor_1','rft_anchor_0.3','pos_anchor_0.3','rft_anchor_1','pos_anchor_1']:
 w=dict(np.load(src/'failure/initial.npz' if name=='frozen' else R/name/'final.npz'))
 cur=roots.copy();seq=[cur.tolist()];actions=[];prob_selected=[]
 for t in range(6):
  probs=bt.prob(bt.logits(w,ev.X[cur]));ac=probs.argmax(1);actions.append(ac.tolist());prob_selected.append(probs[np.arange(len(cur)),ac].tolist());cur=ev.T[cur,ac];seq.append(cur.tolist())
 paths[name]={'root_sequences':seq,'action_sequences':actions,'greedy_action_p':prob_selected}
diag['rescued_root_greedy_paths']=paths
(p/'diagnostics.json').write_text(json.dumps(diag,indent=2)+'\n')
print({k:v for k,v in diag.items() if k!='rescued_root_greedy_paths'})
