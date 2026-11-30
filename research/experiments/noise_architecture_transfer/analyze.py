import json,collections,statistics
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
files=list((R/'results').glob('*.json'))+list((R/'stateless/results').glob('*.json'))
rows=[json.loads(f.read_text()) for f in files]
assert len(rows)==240,len(rows)
g=collections.defaultdict(list)
for r in rows:g[r['domain'],r['kind'],r['mode']].append(r)
for d in ('nand','mixed_min_rps'):
 for s in range(221,227):
  z=[r for r in rows if (r['domain'],r['seed'])==(d,s)]
  assert len(z)==20
  assert len({tuple(r['task_hashes']) for r in z})==1
  assert len({tuple(r['counts'][k] for k in ('attempts','forward_node_ticks','backward_node_ticks')) for r in z})==1
  for k in ('tanh','sign','gru','lstm','stateless'):
   m={r['mode']:r for r in z if r['kind']==k}
   assert m['fixed']['fork']==m['noise30']['fork'];assert m['ce']['fork']==m['ce_noise']['fork']
 for name in [r for r in rows if r['domain']==d][0]['eval']:
  assert len({r['eval'][name]['bank_sha256'] for r in rows if r['domain']==d})==1
def qual(r):
 e=r['eval']
 if r['domain']=='nand':return e['full-3']['expected']>=.99
 return all(e[f'hom{k}-d1-enum']['greedy']==9 and min(np.array(e[f'hom{k}-d3-enum']['correct_by_class'])/e[f'hom{k}-d3-enum']['classes'])>=.99 for k in (0,1))
def pct(r,k,metric='greedy',bank='eval'):
 a=r[bank][k]
 return 100*(a[metric] if metric=='expected' else a[metric]/(a['gate_count'] if metric=='gate_correct' else a['n']/2 if metric=='pair_both' else a['n']))
def m(z,k,metric='greedy',bank='eval'):
 return f'{np.mean([pct(r,k,metric,bank) for r in z]):.2f}'
def count(z,fn):return f'{sum(fn(r) for r in z)}/{len(z)}'
md=['# Stronger architectures, discrete state alternatives, and hidden noise',
'240 endpoints complete; six paired fresh seeds for each of five cells, two tasks and four objectives. All paired task/bank hashes, within-cell checkpoint forks, proposal counts and node-tick budgets verified. No intermediate supervision. Observed effects are limited to these supplied graph processors, not replication of published algorithmic reasoning networks.',
'## NAND: end-to-end 3000-update training','',
'Greedy percentages. Native qualification = expected ≥99% at full depth3. Entire graph exact scores all internal gates (not just designated root) on random DAG bank. Extended horizon = 4(D+1).',
'',
'| Cell | Objective | Params | Native-qualified | Native | Irregular256 | Extended irregular256 | Whole DAG exact | Perfect irregular and DAG models |',
'|---|---|---:|---:|---:|---:|---:|---:|---:|']
for k in ('tanh','sign','gru','lstm','stateless'):
 for mode in ('fixed','noise30','ce','ce_noise'):
  z=g['nand',k,mode]
  md.append(f'| {k} | {mode} | {z[0]["params"]} | {count(z,qual)} | {m(z,"full-3")} | {m(z,"irregular-256")} | {m(z,"irregular-256",bank="extended")} | {m(z,"dag100","all_gates")} | {count(z,lambda r: pct(r,"irregular-256")==100 and pct(r,"dag100","all_gates")==100)} |')
md+=['','## Mixed MIN/RPS','',
'Initial homogeneous-only endpoint recorded at update3000. All arms then trained on 50% shallow mixed prompts to 4200. Qualification requires both primitive tables perfect and both homogeneous depth3 worst-class ≥99%, not a filter on primary scores. Deep balanced targets and matched counterfactual operator flips use exact prior mixed banks.',
'',
'| Cell | Objective | Params | Native-qualified | Initial mixed d2 | Final mixed d2 | Deep mixed d8 | Irregular256 | Whole DAG exact | Deep flip both |',
'|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for k in ('tanh','sign','gru','lstm','stateless'):
 for mode in ('fixed','noise30','ce','ce_noise'):
  z=g['mixed_min_rps',k,mode]
  md.append(f'| {k} | {mode} | {z[0]["params"]} | {count(z,qual)} | {m(z,"mixed-d2-enum",bank="initial_mixed_endpoint")} | {m(z,"mixed-d2-enum")} | {m(z,"mixed-d8-balanced")} | {m(z,"mixed-irregular256")} | {m(z,"mixed-dag100","all_gates")} | {m(z,"flip-d8","pair_both")} |')
md+=['','## Paired noise gains and joint-native-qualified diagnostics','',
'Primary = greedy irregular256 (NAND) or balanced mixed depth8 (MIN/RPS). Joint qualification after training is descriptive, not causal. Gains are in percentage points.',
'',
'| Domain | Cell | Objective | Mean paired gain | Seed-wise positive | Joint-qualified pairs | Joint-qualified gain |',
'|---|---|---|---:|---:|---:|---:|']
for d in ('nand','mixed_min_rps'):
 key='irregular-256' if d=='nand' else 'mixed-d8-balanced'
 for k in ('tanh','sign','gru','lstm','stateless'):
  for a,b in [('fixed','noise30'),('ce','ce_noise')]:
   A={r['seed']:r for r in g[d,k,a]};B={r['seed']:r for r in g[d,k,b]}
   delta={s:pct(B[s],key)-pct(A[s],key) for s in A};joint=[v for s,v in delta.items() if qual(A[s]) and qual(B[s])]
   md.append(f'| {d} | {k} | {a} | {np.mean(list(delta.values())):+.2f} | {sum(v>0 for v in delta.values())}/6 | {len(joint)}/6 | {np.mean(joint):+.2f} |' if joint else f'| {d} | {k} | {a} | {np.mean(list(delta.values())):+.2f} | {sum(v>0 for v in delta.values())}/6 | 0/6 | — |')
md+=['','## Compute','',
'All cells use identical node ticks and proposals per seed. Estimated recurrent matmul FLOPs count the main self/neighbor matrices (forward + 2×backward), not nonlinearities, input/output projections or discrete STE operations. Gated cells have private state/elementwise ops and different initialization widths; estimates cannot equate all actual compute.',
'',
'| Domain | Cell | Parameters | Estimated matmul GFLOPs | Proposal count |',
'|---|---|---:|---:|---:|']
for d in ('nand','mixed_min_rps'):
 for k in ('tanh','sign','gru','lstm','stateless'):
  z=g[d,k,'fixed'];md.append(f'| {d} | {k} | {z[0]["params"]} | {np.mean([r["approx_matmul_flops"] for r in z])/1e9:.2f} | {z[0]["counts"]["attempts"]} |')
md+=['','Stateless cell removes all self-state history and uses a second feedforward tanh layer instead. At clean inference each node stabilizes exactly by its depth+1; a bitwise check on randomly initialized weights and both DAG generators matched D+1 to 2(D+1). Thus it isolates compositional representations from recurrent settling.','All individual seed outcomes and parameter weights in results/ (archived if needed). The discrete model is a hard ±1 vector with biased STE and a continuous readout; no symbolic states or oracle labels. LSTM receives noise on communicated h only; c untouched. Cross-cell comparisons are approximately parameter-matched, not exact arithmetic-equivalent; within-cell noise pairs are exact task/compute controls.']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n');print('\n'.join(md[:55]))
