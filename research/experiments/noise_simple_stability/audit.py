from pathlib import Path
import hashlib,json,collections
import numpy as np
import run,named as n
R=Path(__file__).resolve().parent
for line in (R/'remote_sources.sha256').read_text().splitlines():
 h,f=line.split();p=R.parent/'noise_competent_fork/results'/Path(f).name if f.startswith('old/') else R/f;assert hashlib.sha256(p.read_bytes()).hexdigest()==h
for d in ('nand','rps','minimax'):
 for s in (42,43,44):
  for m in ('fixed','noise30'):
   a=json.loads((R/'results'/f'{d}-{s}-{m}.json').read_text());b=json.loads((R.parent/'noise_capacity_comparison/results'/f'{d}-{s}-{m}-h{2 if d=="nand" else 16}-u0.json').read_text());assert a['fork']==b['fork'] and a['weights']==b['weights']
# Reconstruct the exact task-node schedule of the 16 copied calibration batches.
# It is independent of model weights and action outcomes. No training replay.
cost={}
for d in ('nand','rps','minimax','minrps'):
 for seed in (42,43,44):
  tr=np.random.default_rng(seed+10000);ticks=0
  for i in range(1,1817):
   ch,x,y=run.make(None,d,tr,i)
   if i>1800:ticks+=6*192*len(ch)
  cost[f'{d}-{seed}']={'base_calibration_forward':ticks,'base_calibration_backward':ticks,'jacobian_aux_forward':0,'jacobian_aux_backward':ticks,'consistency_aux_forward':ticks,'consistency_aux_backward':ticks}
(R/'calibration_cost.json').write_text(json.dumps(cost,indent=2)+'\n')
print('source manifests, 18 exact baseline endpoints, and reconstructed calibration costs checked')
