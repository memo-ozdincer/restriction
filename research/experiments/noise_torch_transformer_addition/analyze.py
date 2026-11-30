import collections,json,hashlib
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
rs=[json.loads(f.read_text()) for f in (R/'results').glob('*.json')];assert len(rs)==32
g=collections.defaultdict(list)
for r in rs:g[r['arch'],r['mode']].append(r)
for a in ('global','local'):
 for s in (42,43,44,45):
  q={r['mode']:r for r in rs if r['arch']==a and r['seed']==s};assert q['rl']['fork']==q['rl_noise']['fork'] and q['ce']['fork']==q['ce_noise']['fork']
  for k in ('attempts','node_ticks','attention_pair_ticks'):assert len({r['counts'][k] for r in q.values()})==1
for e in rs[0]['eval']:assert len({r['eval'][e]['bank_sha256'] for r in rs})==1
md=['# Recurrent relative-position Transformer addition','', '32 matched PyTorch training endpoints, width32, 8901 parameters, two attention interfaces. No supplied arithmetic DAG. All source bank/fork/compute checks passed. Each cell mean expected exact whole-word correctness (%), with every seed retained. Native evaluation at six ticks, wider at 2(w+1).','',
'| Processor | Objective | Native5 | Random8 | Random16 | Random32 | Random64 | Random128 | Forced propagate32 | Internal generate32 |','|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
keys=('5-random-6','8-random-18','16-random-34','32-random-66','64-random-130','128-random-258','32-propagate-66','32-generate-66')
for k,z in sorted(g.items()):md.append(f'| {k[0]} | {k[1]} | '+' | '.join(f'{100*np.mean([r["eval"][e]["expected"] for r in z]):.2f}' for e in keys)+' |')
md+=['','Terminal-only RL does not achieve native competence in this screen, so its negative extrapolation result is not a fair test of post-acquisition stability. CE native competent at both architectures; noise improves some wider banks, worsens others. Neither reliably solves long random addition. Local attention has stronger length-compatible bias than full attention in this experiment; this is not a reproduction of published position-coupling architecture.']
fs=[json.loads(f.read_text()) for f in (R/'forks').glob('*.json')]
if fs:
 assert len(fs)==16
 fg=collections.defaultdict(list)
 for r in fs:
  p=R/'results'/f'{r["arch"]}-{r["seed"]}-ce.json';assert hashlib.sha256(p.read_bytes()).hexdigest()==r['fork_sha256'];fg[r['arch'],r['mode']].append(r)
 for a in ('global','local'):
  for s in (42,43,44,45):
   q=[r for r in fs if r['arch']==a and r['seed']==s];assert len(q)==2
   for k in ('attempts','node_ticks','attention_pair_ticks'):assert len({r['counts'][k] for r in q})==1
 for e in fs[0]['eval']:assert len({r['eval'][e]['bank_sha256'] for r in fs+rs})==1
 md+=['','## Competent CE to terminal-RL fork','','Same frozen ordinary CE checkpoint, identical newly initialized Adam, same 1200-update terminal-only RL budgets, no test selection. This is not RL from scratch.','','| Processor | Branch | Native5 | Random8 | Random16 | Random32 | Random64 | Random128 | Forced propagate32 | Internal generate32 | Mixed groups |','|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 for a in ('global','local'):
  for m,z in [('frozen',g[a,'ce']),('ordinary',fg[a,'ordinary']),('noise',fg[a,'noise'])]:
   md.append(f'| {a} | {m} | '+' | '.join(f'{100*np.mean([r["eval"][e]["expected"] for r in z]):.2f}' for e in keys)+ f' | {sum(r["counts"]["mixed"] for r in z) if m!="frozen" else "—"} |')
(R/'RESULTS.md').write_text('\n'.join(md)+'\n')
print('\n'.join(md))
