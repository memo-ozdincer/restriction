import collections,json,hashlib
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
rs=[json.loads(f.read_text()) for f in (R/'results').glob('*.json')];assert len(rs)==20;g=collections.defaultdict(list)
for r in rs:g[r['mode']].append(r)
for s in (42,43,44,45):
 z={m:next(r for r in g[m] if r['seed']==s) for m in g};assert len({z[m]['fork'] for m in ('ordinary','exposure','rootnoise','both')})==1
 for m in g:
  assert z[m]['counts']['proposals']==640000 and z[m]['counts']['forward_ticks']==19200000
  assert z[m]['counts']['root_wins']==0 # specifically observed in this panel; not training assumption
 for a,b in [('ordinary','rootnoise'),('exposure','both')]:
  assert z[a]['weights']==z[b]['weights'],(s,a,b)
md=['# Rare reversible synthesis results','','20 matched recurrent runs, exact original four-wire target (minimum 10 gates, 39 shortest paths). Prior ordinary and goal-local exposure failed root transfer. Separate root-only control. All exposure arms share exact same seed-specific fork at 3000; paired Adam/action streams. Exact shortest-path probability computed from the previously certified DAG only during offline evaluation, never used for training. All terminal success trajectories independently scalar replayed.','',
'| Mode | Native goal4 at switch | Final goal5 | Final goal8 | Root training hits | Exact root probability range (final) |','|---|---:|---:|---:|---:|---|']
for m,z in sorted(g.items()):
 sw=[r['history'][5]['eval']['goal4']['hits']/256 for r in z];e=[r['history'][-1]['eval'] for r in z];p=[v['exact_root'] for v in e]
 md.append(f'| {m} | {100*np.mean(sw):.2f}% | {100*np.mean([v["goal5"]["hits"]/256 for v in e]):.2f}% | {100*np.mean([v["goal8"]["hits"]/256 for v in e]):.2f}% | {sum(r["counts"]["root_wins"] for r in z)} | {min(p):.2e}–{max(p):.2e} |')
md+=['','No actual root discovery. All exposure arms have root probability many orders below the untrained root-only policy (uniform 3.46e-14). Noise marginally increases assisted native competence but does not recover an end-to-end strategy. Root-phase noise changes sampled exploratory actions but produces zero positive rewards; with identical optimizer state, the ordinary/noisy root branches end with bitwise identical weights. This is the same reward-access barrier observed previously, not a failure of numerical verification.']
if (R/'frozen').exists():
 f=[json.loads(p.read_text()) for p in (R/'frozen').glob('*.json')];assert len(f)==20
 for r in f:assert r['policy_sha256']==hashlib.sha256((R/'results'/f'{r["mode"]}-{r["seed"]}.json').read_bytes()).hexdigest()
 assert len({json.dumps(r['bank_hashes'],sort_keys=True) for r in f})==1
 fg=collections.defaultdict(list)
 for r in f:fg[r['mode']].append(r)
 md+=['','## Frozen recurrence and difficulty scaling','','| Arm | Inner ticks | Exact root probability range | Goal4 | Goal5 | Goal8 | Goal10 |','|---|---:|---|---:|---:|---:|---:|']
 for m,z in sorted(fg.items()):
  for t in (1,3,6,12,24):
   a=[r['eval'][f'ticks{t}'] for r in z];p=[v['exact_root'] for v in a]
   md.append(f'| {m} | {t} | {min(p):.2e}–{max(p):.2e} | '+' | '.join(f'{100*np.mean([v["samples"][k]["hits"]/256 for v in a]):.2f}%' for k in ('goal4','goal5','goal8','goal10'))+' |')
 md+=['','## Longer action horizons (relaxed task, distinct from exact10 objective)','','| Arm | Inner ticks | Action horizon | Root hits /4096 | Goal10 success |','|---|---:|---:|---:|---:|']
 for m,z in sorted(fg.items()):
  for t in (3,12):
   for h in (16,24,32,64):
    a=[r['eval'][f'ticks{t}-h{h}'] for r in z];md.append(f'| {m} | {t} | {h} | {sum(v["root"]["hits"] for v in a)}/4096 | {100*np.mean([v["goal10"]["hits"]/256 for v in a]):.2f}% |')
 md+=['','## Randomized hidden-state initial perturbations','','| Arm | Inner ticks | Clean goal8 | Perturbed goal8 | Clean goal10 | Perturbed goal10 |','|---|---:|---:|---:|---:|---:|']
 for m,z in sorted(fg.items()):
  for t in (3,12):
   a=[r['eval'][f'ticks{t}']['samples'] for r in z];b=[r['eval'][f'perturb{t}'] for r in z];md.append(f'| {m} | {t} | '+' | '.join(f'{100*np.mean([v[k]["hits"]/256 for v in q]):.2f}%' for k in ('goal8','goal10') for q in (a,b))+' |')
 md+=['','Recurrence ticks change the policy, action-budget extension relaxes the task, and perturbation is a frozen robustness diagnostic. The fixed-width, fixed-target architecture cannot extrapolate to more wires; no claim of general problem size scaling.']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n');print('\n'.join(md[:14]))
