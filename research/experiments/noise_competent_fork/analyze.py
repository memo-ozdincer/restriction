import json,math,collections
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
SEEDS=(137,271)
BRANCHES=('frozen','ordinary','noise')
BANKS=('full-3','full-5','full-8','full-12','irregular-256','dag-32')
def pct(x):return f'{100*x:.2f}'
def mean(x):return float(np.mean(x)) if len(x) else None
def show(x):return 'n/a' if x is None else pct(x)
def avg(r,b,k,h='registered',metric='exact'):
 return mean([x['branches'][b]['eval'][k][h][metric] for x in r])
def fraction(x,metric):
 e=x['branches'][metric]['eval'];p=e['primitive'];return p['correct']==p['n']
def rank(a):
 s=np.argsort(a);r=np.zeros(len(a));start=0
 while start<len(a):
  end=start+1
  while end<len(a) and a[s[end]]==a[s[start]]:end+=1
  r[s[start:end]]=(start+end-1)/2;start=end
 return r
def spearman(x,y):
 if len(x)<3:return None
 x,y=rank(np.array(x)),rank(np.array(y));return float(np.corrcoef(x,y)[0,1]) if x.std()>0 and y.std()>0 else None
def summary():
 panel=json.loads((ROOT/'panel.json').read_text());R=[json.loads(p.read_text()) for p in (ROOT/'results').glob('*.json')]
 assert len(R)==72;assert {(r['table']['id'],r['seed']) for r in R}=={(i,s) for i in range(36) for s in SEEDS}
 R.sort(key=lambda r:(r['table']['id'],r['seed']));Q=[r for r in R if r['qualified']];groups=collections.defaultdict(list)
 for r in R:
  assert r['table']==panel['tables'][r['table']['id']]
  assert r['qualified']==(r['primitive']['correct']==r['primitive']['n'] and r['native']['exact']>=.95)
  if r['qualified']:
   groups[r['table']['id']].append(r);b=r['branches'];assert b['ordinary']['counts']['draw_sha256']==b['noise']['counts']['draw_sha256'];assert b['ordinary']['counts']['task_sha256']==b['noise']['counts']['task_sha256']
   assert all(b['ordinary']['counts'][k]==b['noise']['counts'][k] for k in ('forward_node_ticks','backward_node_ticks','attempts'))
   assert b['frozen']['eval']['native']==r['native'];assert b['frozen']['eval']['primitive']==r['primitive']
   for k in BANKS:
    assert len({b[z]['eval'][k]['bank_sha256'] for z in BRANCHES})==1
   for k in BRANCHES:
    assert b[k]['eval']['primitive']['truth']==r['primitive']['truth']
  else:assert 'branches' not in r
 T=[dict(id=i,predicted=rr[0]['table']['predicted_gain'],predicted_group=rr[0]['table']['predicted_group'],n=len(rr),frozen=avg(rr,'frozen','irregular-256'),ordinary=avg(rr,'ordinary','irregular-256'),noise=avg(rr,'noise','irregular-256')) for i,rr in groups.items()]
 for t in T:t['gain']=t['noise']-t['ordinary']
 M=['# Competent-checkpoint forks: results','',f'All 72 prefixes (36 fresh operations × two seeds) accounted for. {sum(r["primitive"]["correct"]==r["primitive"]["n"] for r in R)} /72 passed every primitive entry; {sum(r["native"]["exact"]>=.95 for r in R)} /72 passed depth-3 expected ≥95%. **{len(Q)}/72 qualified both ({len(groups)}/36 distinct operations).** {len(Q)*2} exact paired continuation runs; no replacement prefixes. Frozen references are identical checkpoint weights.','', '| Cardinality | Family | Primitive pass | Native pass | Both qualify |','|---|---|---:|---:|---:|']
 for C in (3,4):
  for f in ('iid','comm','idem'):
   a=[r for r in R if r['table']['properties']['cardinality']==C and r['table']['family']==f]
   M.append(f'| {C} | {f} | {sum(r["primitive"]["correct"]==r["primitive"]["n"] for r in a)}/{len(a)} | {sum(r["native"]["exact"]>=.95 for r in a)}/{len(a)} | {sum(r["qualified"] for r in a)}/{len(a)} |')
 if not Q:
  M+=['','No qualified checkpoints; no branch effect can be estimated.'];(ROOT/'RESULTS.md').write_text('\n'.join(M)+'\n');return
 M+=['','## Primary endpoint and primitive retention','',
 'Every qualifying checkpoint scored all primitive entries at six ticks and ≥95% native expected accuracy before branching. Below reports results for every qualified seed, without conditioning on after-fork retention.',
 '', '| Branch | Primitive all retained | Native expected | Irregular-256 expected | Irregular-256 greedy | Local clamp terminal (32 ticks) |','|---|---:|---:|---:|---:|---:|']
 for b in BRANCHES:
  e=[r['branches'][b]['eval'] for r in Q];a=mean([x['native']['exact'] for x in e]);g=mean([x['irregular-256']['registered']['correct']/x['irregular-256']['registered']['n'] for x in e]);l=mean([x['local']['correct']/x['local']['n'] for x in e]);M.append(f'| {b} | {sum(fraction(r,b) for r in Q)}/{len(Q)} | {pct(a)} | {pct(avg(Q,b,"irregular-256"))} | {pct(g)} | {pct(l)} |')
 dg=[r['branches']['noise']['eval']['irregular-256']['registered']['exact']-r['branches']['ordinary']['eval']['irregular-256']['registered']['exact'] for r in Q];both=[r for r in Q if all(fraction(r,b) for b in ('noise','ordinary'))]
 M+=['',f'Noise minus ordinary across qualified seed pairs: mean **{pct(mean(dg))} pp**, median {pct(float(np.median(dg)))} pp; positive pairs {sum(d>1e-6 for d in dg)}/{len(dg)}, negative {sum(d< -1e-6 for d in dg)}/{len(dg)}. Equal-weight across distinct qualified operations: **{pct(mean([r["gain"] for r in T]))} pp**. Both branches retain complete primitive table on {len(both)}/{len(Q)} seed pairs. Their paired mean gain is {show(mean([r["branches"]["noise"]["eval"]["irregular-256"]["registered"]["exact"]-r["branches"]["ordinary"]["eval"]["irregular-256"]["registered"]["exact"] for r in both]))} pp (post-treatment diagnostic, not primary).','',
 '### Depth sweep', '', '| Bank | Frozen registered | Ordinary registered | Noise registered | Frozen extended | Ordinary extended | Noise extended |','|---|---:|---:|---:|---:|---:|---:|']
 for k in BANKS:M.append('| '+k+' | '+' | '.join(pct(avg(Q,b,k,h)) for h in ('registered','extended') for b in BRANCHES)+' |')
 M+=['','### Internal gates and class accuracy','', 'Root greedy, represented-class macro greedy, and every internal gate accuracy are policy-weighted means at the registered horizon; labels and per-class correct counts are retained in each raw record. An absent class is not scored as correct or incorrect.','', '| Bank | Branch | Root greedy | Macro class greedy | Internal gate accuracy | Whole graph exact |','|---|---|---:|---:|---:|---:|']
 for k in BANKS:
  for b in BRANCHES:
   A=[x['branches'][b]['eval'][k]['registered'] for x in Q];macro=mean([mean([c/n for c,n in zip(a['class_correct'],a['class_counts']) if n]) for a in A]);M.append(f'| {k} | {b} | {pct(mean([a["correct"]/a["n"] for a in A]))} | {pct(macro)} | {pct(mean([a["gate_correct"]/a["gates"] for a in A]))} | {pct(mean([a["all_correct"]/a["n"] for a in A]))} |')
 M+=['','### Settling and local compositional robustness','', 'Persistent correct is first tick with every subsequent root prediction correct through extended horizon; zero denotes failure. Relapse requires at least one correct→incorrect transition. Median tick/depth is conditional on persistence; report persistent fraction alongside it.','', '| Bank | Branch | Persistent correct (%) | Median persistent tick/(D+1) | Relapse (%) |','|---|---|---:|---:|---:|']
 for k in ('full-8','full-12','irregular-256','dag-32'):
  for b in BRANCHES:
   rows=[v for r in Q for v in r['branches'][b]['eval'][k]['timing']];n=sum(len(v['persistent']) for v in rows);a=[p/(v['depth']+1) for v in rows for p in v['persistent'] if p];rl=sum(sum(v['relapse']) for v in rows)
   M.append(f'| {k} | {b} | {pct(len(a)/n)} | {float(np.median(a)):.3f} | {pct(rl/n)} |' if a else f'| {k} | {b} | 0 | n/a | {pct(rl/n)} |')
 M+=['','| Branch | Local terminal correct (%) | Every trial for entry correct (%) | Median persistent tick (successful) | Relapse (%) |','|---|---:|---:|---:|---:|']
 for b in BRANCHES:
  es=[e for r in Q for e in r['branches'][b]['eval']['local']['entries']];n=sum(e['n'] for e in es);a=[p for e in es for p in e['persistent'] if p];M.append(f'| {b} | {pct(sum(e["correct"] for e in es)/n)} | {pct(sum(e["correct"]==e["n"] for e in es)/len(es))} | {float(np.median(a)):.2f} | {pct(sum(e["relapse"] for e in es)/n)} |')
 M+=['','## Prospective prediction test','',
 f'Prior model fit only on the 39 historical unique C3/C4 width16 operations; fixed alpha 4, predicted gain threshold {pct(panel["predictor"]["cutoff"])} pp. No outcomes from this panel used in fitting. Evaluate only qualified operations, report denominator selection explicitly.','',
 '| Predicted group | Panel operations | Qualified distinct operations | Actual equal-table gain (pp) |','|---|---:|---:|---:|']
 for g in ('high','low'):
  n=sum(t['predicted_group']==g for t in panel['tables']);a=[t for t in T if t['predicted_group']==g];M.append(f'| {g} | {n} | {len(a)} | {show(mean([t["gain"] for t in a]))} |')
 rho=spearman([t['predicted'] for t in T],[t['gain'] for t in T]);M+=['',f'Out-of-sample Spearman rho across qualified operations: {rho if rho is not None else "n/a"}. The panel was not chosen based on scores; conditioning on qualification makes this a selected predictive test. Reports are descriptive, not significance claims.','',
 '### Predeclared checkpoint-headroom prediction','',
 '| Frozen irregular expected | Pairs | Ordinary gain vs frozen (pp) | Noise gain vs frozen (pp) | Noise vs ordinary (pp) |','|---|---:|---:|---:|---:|']
 for name,fn in [('≤85%',lambda x:x<=.85),('>85%',lambda x:x>.85)]:
  a=[r for r in Q if fn(r['branches']['frozen']['eval']['irregular-256']['registered']['exact'])]
  f,o,n=[avg(a,b,'irregular-256') for b in BRANCHES];M.append(f'| {name} | {len(a)} | {show(o-f if a else None)} | {show(n-f if a else None)} | {show(n-o if a else None)} |')
 M+=['','## Table-level outcomes','', '| Table | C | Family | Predicted gain (pp) | Qualified seeds | Frozen | Ordinary | Noise | Gain (pp) |','|---|---:|---|---:|---:|---:|---:|---:|---:|']
 for t in panel['tables']:
  z=next((r for r in T if r['id']==t['id']),None);M.append(f'| {t["id"]} | {t["properties"]["cardinality"]} | {t["family"]} | {pct(t["predicted_gain"])} | {0 if z is None else z["n"]}/2 | '+('— | — | — | —' if z is None else ' | '.join(pct(z[k]) for k in ('frozen','ordinary','noise','gain')))+' |')
 M+=['','All matched continuation draws, task hashes and compute counts, and evaluation bank hashes checked. **Noisy and ordinary arms fork from the same complete optimizer checkpoint.** Weight and optimizer initialization/training code follows the historical finite table baseline. Output-class macro scores supplement, not replace, the natural-leaf primary metric. Table draws are distinct by exact arrays, not necessarily distinct modulo relabeling. The local child pools are sampled from true classes without decoder filtering; branch-specific hidden values differ by design. This test is empirical, not a proof of local stability.']
 (ROOT/'RESULTS.md').write_text('\n'.join(M)+'\n');(ROOT/'table_results.json').write_text(json.dumps(T,indent=2)+'\n')
if __name__=='__main__':summary()
