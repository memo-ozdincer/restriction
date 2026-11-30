"""Aggregate all paired runs; verify graph banks and original budgets."""
from pathlib import Path
import collections,json,hashlib
import numpy as np
R=Path(__file__).resolve().parent
rows=[json.loads(f.read_text()) for f in (R/'results').glob('*.json')]
assert len(rows)==32
g=collections.defaultdict(list)
for r in rows:g[r['objective'],r['mode']].append(r)
banksha=hashlib.sha256((R/'bank.json').read_bytes()).hexdigest()
assert len({r['bank_sha256'] for r in rows})==1 and rows[0]['bank_sha256']==banksha
for obj in ('cut','mis'):
 A={r['seed']:r for r in g[obj,'fixed']};B={r['seed']:r for r in g[obj,'noise30']}
 assert set(A)==set(B)==set(range(42,50))
 for s in A:
  assert A[s]['fork']==B[s]['fork'] and A[s]['task_sha256']==B[s]['task_sha256']
  for k in ('attempts','node_ticks'):assert A[s]['counts'][k]==B[s]['counts'][k]
  assert A[s]['history'][2]==B[s]['history'][2]
def arr(obj,m,k):return [q for r in g[obj,m] for q in r['eval'][k]]
def av(a,fn):return float(np.mean([fn(r) for r in a]))
def pct(a):return f'{100*a:.2f}'
def primary(a):return av(a,lambda q:q['score']['12-greedy']['mean'])
def best(a):return av(a,lambda q:q['score']['12-greedy']['best'])
def valid(a):return av(a,lambda q:q['score']['12-greedy']['valid']/q['score']['12-greedy']['n'])
def size(a):
 vals=[q['score']['12-greedy']['size'] for q in a if q['score']['12-greedy']['size'] is not None]
 return pct(np.mean(vals)) if vals else '—'
def ref(a,key,which='mean'):return av(a,lambda q:q['ref'][key][which])
keys=list(rows[0]['eval'])
md=['# Terminal-only combinatorial optimization','',
'All 32 paired runs completed (8 seeds each × MaxCut/MIS × ordinary/noise). Exact common-prefix hashes, training task streams, node-tick budgets, and held-out graph bank hashes verified. No learned target or operation DAG supplied. The input is problem adjacency plus random symmetry-breaking node features and degree. Training graphs n8–20 cubic. Every endpoint uses the same fixed test graphs/feature draws; no inference noise, no local repair applied to neural candidates. Values are means across fixed graphs, seeds and eight feature variants. The best-of-eight is averaged over graphs and seeds; it does not combine different trained policies. Larger solvers below are heuristic feasible reference baselines, not exact optima except specified.','',
'## MaxCut: fraction of edges cut at fixed inference step 12','','| Graph bank | Ordinary greedy | Noise greedy | Ordinary best/8 | Noise best/8 | Random mean | Random+flip best/8 | Spectral+flip | Exact opt / numeric spectral upper |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for k in keys:
 a=arr('cut','fixed',k);b=arr('cut','noise30',k);opt=a[0]['ref']['opt'];upper=av(a,lambda q:q['ref']['opt'] if opt is not None else q['ref']['upper'])
 md.append('| '+ ' | '.join([k,pct(primary(a)),pct(primary(b)),pct(best(a)),pct(best(b)),pct(ref(a,'random')),pct(ref(a,'flip','best')),pct(ref(a,'spectral_flip')),pct(upper)])+' |')
md+=['','## Maximum independent set: feasible selected vertices / n','','Infeasible outputs receive exactly zero, including large infeasible sets. Validity is separately recorded.','',
'| Graph bank | Ordinary objective | Noise objective | Ordinary validity | Noise validity | Ordinary best/8 | Noise best/8 | Min-degree best/8 | Exact opt / matching upper |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for k in keys:
 a=arr('mis','fixed',k);b=arr('mis','noise30',k);opt=a[0]['ref']['opt'];upper=av(a,lambda q:q['ref']['opt'] if opt is not None else q['ref']['upper'])
 md.append('| '+' | '.join([k,pct(primary(a)),pct(primary(b)),pct(valid(a)),pct(valid(b)),pct(best(a)),pct(best(b)),pct(ref(a,'min_degree','best')),pct(upper)])+' |')
md+=['','## Timing and stochastic performance','','| Objective | Bank | Ordinary greedy t6/12/24 | Noise greedy t6/12/24 | Ordinary sampled t12 | Noise sampled t12 |','|---|---|---|---|---:|---:|']
for obj in ('cut','mis'):
 for k in keys:
  a,b=arr(obj,'fixed',k),arr(obj,'noise30',k)
  ts=lambda z:'/'.join(pct(av(z,lambda q:q['score'][f'{t}-greedy']['mean'])) for t in (6,12,24))
  md.append(f'| {obj} | {k} | {ts(a)} | {ts(b)} | {pct(av(a,lambda q:q["score"]["12-sample"]["mean"]))} | {pct(av(b,lambda q:q["score"]["12-sample"]["mean"]))} |')
md+=['','## Paired primary deltas (percentage points)','',
'| Objective | Bank | Mean noise − ordinary | Seeds improved | Min delta | Max delta |','|---|---|---:|---:|---:|---:|']
for obj in ('cut','mis'):
 for k in keys:
  aa={r['seed']:primary(r['eval'][k]) for r in g[obj,'fixed']};bb={r['seed']:primary(r['eval'][k]) for r in g[obj,'noise30']};d=np.array([100*(bb[s]-aa[s]) for s in aa])
  md.append(f'| {obj} | {k} | {d.mean():+.2f} | {sum(d>0)}/8 | {d.min():+.2f} | {d.max():+.2f} |')
md+=['','## Terminal training signal','','| Objective | Arm | Mean reward first 1800 | Mean reward last1200 | Valid fraction last1200 | Mixed groups last1200 |','|---|---|---:|---:|---:|---:|']
for obj in ('cut','mis'):
 for m in ('fixed','noise30'):
  rr=g[obj,m];prefix=[r['history'][2]['counts'] for r in rr];end=[r['counts'] for r in rr];a=[p['reward_sum']/p['attempts'] for p in prefix];b=[(q['reward_sum']-p['reward_sum'])/(q['attempts']-p['attempts']) for p,q in zip(prefix,end)];c=[(q['valid']-p['valid'])/(q['attempts']-p['attempts']) for p,q in zip(prefix,end)];d=[q['mixed']-p['mixed'] for p,q in zip(prefix,end)]
  md.append(f'| {obj} | {m} | {pct(np.mean(a))} | {pct(np.mean(b))} | {pct(np.mean(c))} | {np.mean(d):.0f} |')
md+=['','## Interpretation limits','',
'MaxCut and MIS are NP-hard optimization problems, not directly a P versus NP test. Exact small-graph reference optima come from exhaustive enumeration at n16/20. Cubic bipartite graphs have exact MaxCut optimum all edges and MIS optimum n/2 (regular bipartite perfect matching). The floating spectral upper estimate nλmax(L)/4 capped by m is a numerical reference, not an interval-certified upper bound; matching upper bound for MIS is combinatorially valid but can be loose. Training reward uses neither bound nor heuristic. A fixed small number of local message-passing ticks cannot generally solve long-range arbitrary graph optimization; poor performance therefore does not disprove all noise-based combinatorial methods. Positive performance must be distinguished from matching robust conventional heuristics or exact scalable algorithms.']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n')
print('\n'.join(md[:35]))
