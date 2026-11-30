import json,sys,statistics
from pathlib import Path
import numpy as np
import run
p=Path(sys.argv[1]);data={(m,s):json.loads((p/f'{m}-{s}.json').read_text()) for m in run.MODES for s in range(42,46)}
for s in range(42,46):
 rows=[data[m,s] for m in run.MODES]
 for k in ('fork_hash','task_sha256'):assert len({r[k] for r in rows})==1
 for k in ('attempts','forward_node_ticks','backward_node_ticks'):assert len({r['counts'][k] for r in rows})==1
for m in run.MODES:
 print(m,{f'{w}/{t}':round(statistics.mean(data[m,s]['eval'][f'{w}-random'][str(t)]['exact'] for s in range(42,46)),4) for w,t in ((5,6),(8,12),(16,32),(32,64))})

for (m,s),d in data.items():
 w={k:np.array(v,'f') for k,v in d['weights'].items()}
 e=run.evaluate(w,d['config']['eval_n'])
 for split in e:
  for tick,z in e[split].items():
   old=d['eval'][split][tick];assert z['sampled']==old['sampled'] and z['greedy']==old['greedy'] and abs(z['exact']-old['exact'])<1e-6
print('Saved-policy replay all 16 policies passed')
