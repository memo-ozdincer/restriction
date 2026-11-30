import collections,json,hashlib
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent;rows=[json.loads(f.read_text()) for f in (R/'results').glob('*.json')];assert len(rows)==203,len(rows)
g=collections.defaultdict(list);tables=collections.defaultdict(list)
for r in rows:(tables[r['mode']] if r['source'] else g[r['domain'],r['mode']]).append(r)
oldroot=R.parent/'noise_competent_fork/results';old=[json.loads((oldroot/x['name']).read_text()) for x in json.loads((R.parent/'noise_stability_controls/qualified_manifest.json').read_text())]
for key,z in collections.defaultdict(list).items():pass
for d in ('nand','rps','minimax','minrps'):
 for s in (42,43,44):
  z=[r for r in rows if r['domain']==d and r['seed']==s];assert len(z)==9 and len({r['fork'] for r in z})==1
  for k in ('attempts','forward_node_ticks','backward_node_ticks','task_sha256','draw_sha256'):assert len({r['counts'][k] for r in z})==1
for r in [x for v in tables.values() for x in v]:
 o=next(x for x in old if x['table']['id']==r['table'] and x['seed']==r['seed']);assert o['fork']==r['fork']
 for k in ('attempts','forward_node_ticks','backward_node_ticks','task_sha256','draw_sha256'):assert o['branches']['ordinary']['counts'][k]==r['counts'][k]
 for k,v in r['eval'].items():
  if 'bank_sha256'in v:assert v['bank_sha256']==o['branches']['ordinary']['eval'][k]['bank_sha256']
md=['# Simpler stability mechanisms — results','','All 203 runs complete, no model selection, common fork/task/draw hashes and base node-ticks audited. Extra regularizer evaluations counted separately. All primary evaluation is clean; quantization/mask retained results are a separate interface.','',
'## Competent table forks (19 paired checkpoints)','',
'| Method | Native expected | Primitive retained | Irregular256 expected | Extended | Local clamp | Entire graph exact |','|---|---:|---:|---:|---:|---:|---:|']
def tabline(name,z):
 a=[r['eval'] for r in z];return f'| {name} | {100*np.mean([v["native"]["exact"] for v in a]):.2f} | {sum(v["primitive"]["correct"]==v["primitive"]["n"] for v in a)}/19 | {100*np.mean([v["irregular-256"]["registered"]["exact"] for v in a]):.2f} | {100*np.mean([v["irregular-256"]["extended"]["exact"] for v in a]):.2f} | {100*np.mean([v["local"]["correct"]/v["local"]["n"] for v in a]):.2f} | {100*np.mean([v["irregular-256"]["registered"]["all_correct"]/v["irregular-256"]["registered"]["n"] for v in a]):.2f} |'
for m in ('ordinary','noise'):
 md.append(tabline(m,[r['branches'][m] for r in old]))
for m in ('rademacher','quant25','quant50','bottleneck','horizon'):md.append(tabline(m,tables[m]))
for m in ('floor-jacobian-1','floor-consistency-1','floor-temporal-1','floor-trajectory-1'):
 z=[json.loads(f.read_text())['branches'][m] for f in (R.parent/'noise_stability_controls/floor_results').glob('*.json')];assert len(z)==19;md.append(tabline(m+' (previous)',z))
md+=['','## Named domains (three paired seeds each)','','| Domain | Mode | Native | Deep8 | Irregular256 | Extended irregular | DAG root | DAG gate correctness | DAG all-gate exact | Clean→retained irregular |','|---|---|---:|---:|---:|---:|---:|---:|---:|---|']
for d in ('nand','rps','minimax','minrps'):
 for m in ('fixed','noise30','rademacher','quant25','quant50','bottleneck','horizon','jacobian','consistency'):
  z=g[d,m];a=[r['eval'] for r in z];ret=[r['retained'] for r in z if r['retained'] is not None];rr=f'{100*np.mean([r["irregular-256"]["exact"] for r in ret]):.2f}' if ret else '—'
  md.append(f'| {d} | {m} | {100*np.mean([r["full-3"]["exact"] for r in a]):.2f} | {100*np.mean([r["full-8"]["exact"] for r in a]):.2f} | {100*np.mean([r["irregular-256"]["exact"] for r in a]):.2f} | {100*np.mean([r["irregular-256"]["extended"] for r in a]):.2f} | {100*np.mean([r["dag-32"]["exact"] for r in a]):.2f} | {100*np.mean([r["dag-32"]["gate_accuracy"] for r in a]):.2f} | {sum(r["dag-32"]["all_gate_exact"] for r in a)}/{sum(r["dag-32"]["n"] for r in a)} | {rr} |')
md+=['','## Compute accounting','', 'Base forward and backward node-ticks exactly paired, including randomized horizons (4 and 8 within each 8-replica group). Auxiliary Jacobian/consistency computation adds separate passes and arithmetic; no equal-total-FLOP claim. Quantization adds rounding/STE, hard channel mask changes effective dimension, both retained evaluations alter model interface. Rademacher is same variance but does not prove that higher moments never matter.']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n');print('\n'.join(md))
