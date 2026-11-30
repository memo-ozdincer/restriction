import collections,json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
rs=[json.loads(f.read_text()) for f in (R/'results').glob('*.json')];assert len(rs)==12
g=collections.defaultdict(list)
for r in rs:g[r['algorithm'],r['mode']].append(r)
for task in ('bfs','mis'):
 for s in (40,41,42):
  a,b=[next(r for r in g[task,m] if r['seed']==s) for m in ('fixed','noise30')]
  assert a['initial_hash']==b['initial_hash'];assert a['config']==b['config']
  assert a['node_steps']==b['node_steps'] and a['edge_steps']==b['edge_steps'] and a['steps']==b['steps']==1000
  assert a['noise_calls']==0 and b['noise_calls']>0
md=['# Official DNAR with additional Gaussian feature noise','','12 full runs, 3 paired seeds per task, 1000 updates, h128, original config and dataset generator. Exact source revision 12f3f0bd0a70568386e43b2d841422f28ed53698. Original Gumbel attention, discrete states and teacher-forced hint supervision unchanged. Only training-time pre-bottleneck continuous feature Gaussian noise .3 added in noise arm. Primary final checkpoint, no validation selection.','',
'| Algorithm | Mode | Test node/pointer accuracy | Exact graph accuracy | Verified independent-set feasibility | Verified maximality | Mean subset fraction |','|---|---|---:|---:|---:|---:|---:|']
for task in ('bfs','mis'):
 for m in ('fixed','noise30'):
  z=g[task,m];p='pointer' if task=='bfs' else 'node_mask'
  avg=lambda k:100*np.mean([r['eval'][k] for r in z])
  extra='— | — | —' if task=='bfs' else ' | '.join(f'{avg(k):.2f}%' for k in ('valid','maximal','mean_size_fraction'))
  md.append(f'| {task} | {m} | {avg(p+"_accuracy"):.2f}% | {avg(p+"_accuracy_graph_level"):.2f}% | {extra} |')
md+=['','## Per-seed final metrics and training compute','','| Task | Seed | Mode | Exact graph accuracy | Processor node-steps | Edge-steps | Noise hook calls | Seconds |','|---|---:|---|---:|---:|---:|---:|---:|']
for r in sorted(rs,key=lambda r:(r['algorithm'],r['seed'],r['mode'])):
 p='pointer' if r['algorithm']=='bfs' else 'node_mask';md.append(f'| {r["algorithm"]} | {r["seed"]} | {r["mode"]} | {100*r["eval"][p+"_accuracy_graph_level"]:.2f}% | {r["node_steps"]} | {r["edge_steps"]} | {r["noise_calls"]} | {r["seconds"]:.1f} |')
md+=['','Original software uses hard discrete projections and teacher-forced intermediate execution labels: this is not a direct equal-supervision comparator to terminal RL. The extra Gaussian feature noise does not perturb the teacher-forced next-step discrete state. The official MIS routine imitates a randomized *maximal* independent set algorithm, not optimum maximum independent set. The test distribution here is the upstream ER sampler at n64; no claim of extra adversarial topology validation. The checkpoint weights were not serialized by this wrapper; seed, exact source/config, installed dependencies, metrics and logs are preserved for reproducibility. The published training script uses validation checkpoint saving; the prespecified final checkpoint here avoids selection.']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n');print('\n'.join(md[:10]))
