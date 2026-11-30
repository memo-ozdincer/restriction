import collections,hashlib,json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
rows=[json.loads(f.read_text()) for f in (R/'results').glob('*.json')]
assert len(rows)==8
for s in (42,43,44,45):
 a,b=[next(r for r in rows if r['seed']==s and r['mode']==m) for m in ('fixed','noise30')]
 assert a['fork']==b['fork'] and a['history']==b['history']
 for k in ('episodes','padded_actions','node_ticks'):assert a['counts'][k]==b['counts'][k]
 assert a['bank_sha256']==b['bank_sha256']
bank=json.loads((R/'bank.json').read_text());sol=[list(map(int,l.split())) for l in (R/'solver_output.txt').read_text().splitlines()]
stress=json.loads((R/'stress_bank.json').read_text());base=json.loads((R/'baseline.json').read_text())
md=['# Fifteen-puzzle native action search','', 'Four paired seeds, matched common and intervention work, all rewarded paths independently replayed. Exact fork, action budgets and bank hashes match.','',
      '**Qualification failed:** common ordinary shallow heldout success was only 4.6–5.0%, below the preregistered 70% threshold. Training success was approximately 30%, indicating task-distribution overfit rather than complete reward starvation. This is a negative acquisition/transfer pilot, not evidence against noise on an already competent 15-puzzle baseline.','',
      '| Bank | Recurrent ticks | Ordinary wins | Noise wins |','|---|---:|---:|---:|']
for k in rows[0]['eval']:
 a,b=[[r['eval'][k] for r in rows if r['mode']==m] for m in ('fixed','noise30')]
 md.append(f'| {k} | {a[0]["ticks"]} | {sum(v["wins"] for v in a)}/{sum(v["n"] for v in a)} | {sum(v["wins"] for v in b)}/{sum(v["n"] for v in b)} |')
md+=['','## Classical comparator','', 'The medium/hard bank was filtered for Manhattan-only IDA* difficulty, not stronger solvers. A disjoint additive pattern database (PDB) comparator solves most of the original hard roots. Every reported solved path independently replayed. A stress bank of 16 new roots failing 1M PDB expansions was frozen before model outcomes. This does not establish failure of all modern solvers.','',
     '| Bank | solved ≤10k PDB expansions | solved ≤100k | solved ≤1m |','|---|---:|---:|---:|']
for k,z in [('medium',sol[:24]),('hard',sol[24:]),('stress',[[None,None,0,1000000,None] for _ in stress])]:md.append(f'| {k} | '+ ' | '.join(f'{sum(v[2] and v[3]<=c for v in z)}/{len(z)}' for c in (10000,100000,1000000))+' |')
md+=['','| Baseline | Wins |','|---|---:|']
for k,v in base.items():md.append(f'| {k} | {v["wins"]}/{v["n"]} |')
if (R/'scaling').exists():
 ss=[json.loads(f.read_text()) for f in (R/'scaling').glob('*.json')];assert len(ss)==8
 for r in ss:assert hashlib.sha256((R/'results'/f'{r["seed"]}-{r["mode"]}.json').read_bytes()).hexdigest()==r['model_sha256']
 assert len({r['bank_sha256'] for r in ss})==1
 md+=['','## Frozen action/recurrence scaling','',
 'Every original checkpoint, identical new starts and action draws. First hitting times use one 320-action trajectory per replicate, no noise; reusing trajectory avoids independent sampling at each horizon. 16 trajectories per root per model.','',
 '| Bank | Internal ticks | Ordinary wins ≤16/32/64/80/160/320 | Noise wins ≤16/32/64/80/160/320 | Denominator per arm |','|---|---:|---|---|---:|']
 for k in ss[0]['eval']:
  aa,bb=[[t for r in ss if r['mode']==m for row in r['eval'][k]['rows'] for t in row['first_hit']] for m in ('fixed','noise30')]
  fmt=lambda q:'/'.join(str(sum(0<t<=h for t in q)) for h in (16,32,64,80,160,320))
  md.append(f'| {k} | {ss[0]["eval"][k]["ticks"]} | {fmt(aa)} | {fmt(bb)} | {len(aa)} |')
 md+=['','## Difficulty bins at 320 actions','', '| Bank | Distance or PDB bound | Ordinary, ticks 3/6/12/24 | Noise, ticks 3/6/12/24 |','|---|---|---|---|']
 for b in ('shallow','medium','hard','stress'):
  key='depth' if b=='shallow' else 'pdb';allrows=ss[0]['eval'][f'{b}-6']['rows'];bins=range(1,9) if b=='shallow' else [0,10,20,30,40]
  for lo in bins:
   hi=lo if b=='shallow' else lo+9;sel=[row for row in allrows if lo<=row[key]<=hi]
   if not sel:continue
   def summary(mode):
    out=[]
    for tick in (3,6,12,24):
     t=[t for r in ss if r['mode']==mode for row in r['eval'][f'{b}-{tick}']['rows'] if lo<=row[key]<=hi for t in row['first_hit']];out.append(f'{sum(t>0 for t in t)}/{len(t)}')
    return ', '.join(out)
   md.append(f'| {b} | {lo}–{hi} | {summary("fixed")} | {summary("noise30")} |')
if (R/'curriculum').exists():
 cc=[json.loads(f.read_text()) for f in (R/'curriculum').glob('*-prefix.json')];assert len(cc)==4
 md+=['','## Common curriculum qualification','', '| Seed | Train d1/2 | Unseen d3/4 | Prefix train reward | Qualification |','|---:|---:|---:|---:|---|']
 for r in sorted(cc,key=lambda r:r['seed']):
  q=r['qualification'];a,b=q['train12'],q['hold34'];md.append(f'| {r["seed"]} | {a["wins"]}/{a["n"]} | {b["wins"]}/{b["n"]} | {100*r["counts"]["wins"]/r["counts"]["episodes"]:.2f}% | {q["qualified"]} |')
 md+=['','No prefix passed the fixed qualification, so no treatment fork was run. No further training budget spent.']
if (R/'transfer').exists():
 tr=[json.loads(f.read_text()) for f in (R/'transfer').glob('*.json')];assert len(tr)==8
 prior=R.parent/'noise_cross_domain_panel/results/noise_sliding_tile/results'
 for r in tr:assert hashlib.sha256((prior/f'{r["mode"]}-{r["seed"]}.json').read_bytes()).hexdigest()==r['model_sha256']
 md+=['','## Frozen transfer of native-competent 2×3 policies to larger grids','',
 'No retraining. Same learned local recurrence, same normalized position features and exact action checker. Original 2×3 shallow expected success ~99.9% for both arms. Every new board is fixed and action uniforms are paired. No direct source topology/size calibration was performed.','',
 '| Bank | Internal ticks | Ordinary wins ≤12/24/48/80/160/320 | Noise wins ≤12/24/48/80/160/320 | Denominator per arm |','|---|---:|---|---|---:|']
 for k in tr[0]['eval']:
  aa,bb=[[t for r in tr if r['mode']==m for row in r['eval'][k]['rows'] for t in row['first_hit']] for m in ('fixed','noise30')]
  fmt=lambda q:'/'.join(str(sum(0<t<=h for t in q)) for h in (12,24,48,80,160,320))
  md.append(f'| {k} | {tr[0]["eval"][k]["ticks"]} | {fmt(aa)} | {fmt(bb)} | {len(aa)} |')
 md+=['','### Exact 3×3 depth bins, 320 native actions','', '| Distance | Internal ticks | Ordinary wins | Noise wins |','|---|---:|---:|---:|']
 for b in ('1-6','7-12','13-20','21-31'):
  for tick in (3,6,12,24):
   aa,bb=[[t for r in tr if r['mode']==m for row in r['eval'][f'3x3-{tick}']['rows'] if row['bin']==b for t in row['first_hit']] for m in ('fixed','noise30')]
   md.append(f'| {b} | {tick} | {sum(t>0 for t in aa)}/{len(aa)} | {sum(t>0 for t in bb)}/{len(bb)} |')
(R/'RESULTS.md').write_text('\n'.join(md)+'\n')
print('\n'.join(md[:18]))
