import collections,hashlib,json,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
def wilson(k,n):
 z=1.95996398454;p=k/n;den=1+z*z/n;c=(p+z*z/(2*n))/den;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den;return 100*(c-h),100*(c+h)
rows=[json.loads(f.read_text()) for f in (R/'results').glob('*.json')];training={f.name:json.loads(f.read_text()) for f in (R/'training').glob('*.json')};assert len(rows)==160 and len(training)==160
g=collections.defaultdict(list)
for r in rows:
 g[r['width'],r['mode']].append(r);p=R/'training'/f'{r["seed"]}-{r["width"]}-{r["mode"]}.json';assert hashlib.sha256(p.read_bytes()).hexdigest()==r['source_sha256']
for width in (2,4):
 for s in range(100,120):
  a={m:training[f'{s}-{width}-{m}.json'] for m in ('fixed','noise30','ce','ce_noise')}
  for x,y in [('fixed','noise30'),('ce','ce_noise')]:assert a[x]['fork']==a[y]['fork']
  for k in ('attempts','forward_node_ticks','backward_node_ticks'):assert len({v['counts'][k] for v in a.values()})==1
for e in rows[0]['eval']:
 assert len({r['eval'][e]['bank_sha256'] for r in rows})==1
 assert len({r['eval'][e]['node_ticks'] for r in rows})==1
md=['# Fresh-seed NAND reliability','', 'Prespecified final-update selection, 20 fresh paired initializations per width and objective. Every model tested on identical frozen banks, exhaustive 65,536 multiplications included. Counts are independently trained models, not pooled circuit examples. Wilson intervals are descriptive 95% binomial intervals over fresh seeds; the fixed test battery is not a proof of universal correctness. All source policy hashes, equal budgets, within-objective fork hashes, and evaluation bank hashes verified.','',
'| Parameters | Objective | Native ≥99% | Exhaustive multiply pass | Paired adders pass | All-gate DAG pass | Entire battery pass | 95% Wilson interval |',
'|---:|---|---:|---:|---:|---:|---:|---|']
for (w,m),rs in sorted(g.items()):
 def ok(r,k):return r['eval'][k]['correct']==r['eval'][k]['n']
 nt=sum(training[f'{r["seed"]}-{w}-{m}.json']['eval']['full-3']['exact']>=.99 for r in rs);muls=sum(ok(r,'mul_exhaustive') for r in rs);adds=sum(ok(r,'add_prefix') and ok(r,'add_ripple') for r in rs);dags=sum(ok(r,'dag10') and ok(r,'dag100') for r in rs);p=sum(r['passed'] for r in rs);lo,hi=wilson(p,20)
 md.append(f'| {rs[0]["parameters"]} | {m} | {nt}/20 | {muls}/20 | {adds}/20 | {dags}/20 | {p}/20 | {lo:.1f}–{hi:.1f}% |')
md+=['','## Paired gains, native competence, and extended timing subset','','| Params | Pair | Gain / loss / both pass | Native-pass models that pass entire battery | Extended timing-battery pass (ordinary → noise) |','|---:|---|---|---|---|']
for w in (2,4):
 for a,b in [('fixed','noise30'),('ce','ce_noise')]:
  A={r['seed']:r for r in g[w,a]};B={r['seed']:r for r in g[w,b]}
  gain=sum(not A[s]['passed'] and B[s]['passed'] for s in A);loss=sum(A[s]['passed'] and not B[s]['passed'] for s in A);both=sum(A[s]['passed'] and B[s]['passed'] for s in A)
  def conditional(z,m):
   q=[r for r in z.values() if training[f'{r["seed"]}-{w}-{m}.json']['eval']['full-3']['exact']>=.99]
   return f'{sum(r["passed"] for r in q)}/{len(q)}'
  def ext(z):return sum(all(r['eval'][k]['extended_correct']==r['eval'][k]['n'] for k in ('mul_timing','add_prefix','add_ripple','dag10','dag100')) for r in z.values())
  md.append(f'| {A[100]["parameters"]} | {a} → {b} | {gain} / {loss} / {both} | {conditional(A,a)} → {conditional(B,b)} | {ext(A)}/20 → {ext(B)}/20 |')
md+=['','The extended timing battery includes the predetermined 32-pair multiplier subset, not all 65,536 pairs; it is not an extended exhaustive pass. Native competence is a post-training diagnostic, not a filter on primary seed counts.']
md+=['','## Exact multiplication scores (every seed)','','| Params | Objective | Seed | Correct / 65536 | Entire battery |','|---:|---|---:|---:|---|']
for (w,m),rs in sorted(g.items()):
 for r in sorted(rs,key=lambda r:r['seed']):md.append(f'| {r["parameters"]} | {m} | {r["seed"]} | {r["eval"]["mul_exhaustive"]["correct"]} | {r["passed"]} |')
md+=['','## Timing and failure recovery','', 'Registered = 2(D+1). Extended = 4(D+1). First persistent correctness means first tick after the last observed failure in the finite window, not guaranteed forever. Relapses count correct→incorrect transitions. Exhaustive scoring only at registered horizon; timing on predeclared multiplier subset and all other cases.','',
'| Params | Objective | Bank | Depth | Registered all-case models | Extended all-case models | Median first persistent tick (settled cases) | Median tick/(D+1) | Relapses | Final wrong gates / total |','|---:|---|---|---:|---:|---:|---:|---:|---:|---:|']
for (w,m),rs in sorted(g.items()):
 for k in ('mul_timing','add_prefix','add_ripple','dag10','dag100'):
  a=[r['eval'][k] for r in rs];settled=[t for x in a for t in x['first_persistent_correct'] if t>0];med=np.median(settled) if settled else float('nan')
  md.append(f'| {rs[0]["parameters"]} | {m} | {k} | {a[0]["depth"]} | {sum(x["correct"]==x["n"] for x in a)}/20 | {sum(x["extended_correct"]==x["n"] for x in a)}/20 | {med:.1f} | {med/(a[0]["depth"]+1):.3f} | {sum(sum(x["relapses"]) for x in a)} | {sum(x["final_gate_errors"] for x in a)}/{sum(x["n"]*x["gates"] for x in a)} |')
md+=['','All exhaustive rates, per-case timing records, gate errors, and paired task hashes are present in raw JSON. Argmax of the two logits is used for greedy classification, with tie assigned class zero. No sampling of outputs is required.']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n')
print('\n'.join(md[:14]))
