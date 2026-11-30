"""Audits and complete table-level statistics, including failed tables."""
import collections,json,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
MODES=('rl','rl_noise','ce','ce_noise')
R=[json.loads(f.read_text()) for sub in ('results','census/results','width/results') for f in (ROOT/sub).glob('*.json')]
groups=collections.defaultdict(dict)
for r in R:
 a=r['config'];key=r['table'],a['seed'],a['width'];assert a['mode'] not in groups[key];groups[key][a['mode']]=r
for k,z in groups.items():
 assert set(z)==set(MODES),(k,z.keys())
 assert len({r['initial'] for r in z.values()})==1
 for a,b in (('rl','rl_noise'),('ce','ce_noise')):assert z[a]['fork']==z[b]['fork']
 for c in ('forward_node_ticks','backward_node_ticks','attempts'):assert len({r['counts'][c] for r in z.values()})==1
 for e in z['rl']['eval']:assert len({r['eval'][e]['bank_sha256'] for r in z.values()})==1
bytable=collections.defaultdict(list)
for r in R:bytable[r['table'],r['config']['width'],r['config']['mode']].append(r)
def mean(rs,k):return float(np.mean([r['eval'][k]['exact'] for r in rs]))
def record(i,width):
 rs={m:bytable[i,width,m] for m in MODES};r=rs['rl'][0];p=r['properties'];out=dict(id=i,family=r['family'],width=width,properties=p,operation=r['operation'],params=r['parameters'],metrics={})
 for m in MODES:
  z=rs[m];assert len(z)==2
  metrics={k:mean(z,k) for k in z[0]['eval']};metrics['native_greedy']=float(np.mean([a['eval']['full-3']['greedy']/a['eval']['full-3']['n'] for a in z]));metrics['irregular_greedy']=float(np.mean([a['eval']['irregular-256']['greedy']/a['eval']['irregular-256']['n'] for a in z]));metrics['majority']=max(z[0]['eval']['irregular-256']['labels'])/z[0]['eval']['irregular-256']['n']
  metrics['main_recurrent_flops']=int(2*width*width*(2 if p['commutative'] else 3)*(z[0]['counts']['forward_node_ticks']+2*z[0]['counts']['backward_node_ticks']))
  metrics['eval_main_recurrent_flops']=int(2*width*width*(2 if p['commutative'] else 3)*z[0]['eval']['irregular-256']['node_ticks'])
  out['metrics'][m]=metrics
 return out
rows=[record(i,w) for i,w,m in sorted(bytable) if m=='rl'];main=[r for r in rows if r['width']==16];unique={r['properties']['sha256']:r for r in main}
assert len(main)==120 and len(unique)==109
def meanrow(a,key):return [float(np.mean([r['metrics'][m][key] for r in a])) for m in MODES]
def line(name,a):
 na=meanrow(a,'full-3');ood=meanrow(a,'irregular-256');base=np.mean([r['metrics']['rl']['majority'] for r in a]);return f'| {name} | {len(a)} | '+ ' | '.join(f'{100*v:.1f}' for v in na+ood)+f' | {100*base:.1f} |'
md=['# Finite-operation table study','',f'{len(main)} draws, {len(unique)} distinct tables, {len(groups)} matched table/seed/width quartets, {len(R)} total trained records. Every table retained. Exact initial and fork hashes, training budgets and held-out bank hashes audited.','',
'Natural uniform leaves rather than balanced output classes: some operations are trivial due to strongly concentrated outputs. The majority column is the mean per-bank constant-class ceiling; these are expected accuracies, not macro recall. Duplicated exact tables are excluded from the unique-weighted summary.','',
'| Bank | Tables | Native RL | Native noise RL | Native CE | Native noise CE | OOD RL | OOD noise RL | OOD CE | OOD noise CE | OOD majority |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|',line('All draws',main),line('All distinct',list(unique.values()))]
for c in (2,3,4,8,16,32):md.append(line(str(c),[r for r in unique.values() if r['properties']['cardinality']==c]))
for prop,fn in [('Associative',lambda p:p['associativity']==1),('Non-associative',lambda p:p['associativity']<1),('Commutative',lambda p:p['commutative']),('Noncommutative',lambda p:not p['commutative']),('Idempotent',lambda p:p['idempotence']==1),('Non-idempotent',lambda p:p['idempotence']<1)]:
 md.append(line(prop,[r for r in unique.values() if fn(r['properties'])]))
# Outcome-conditional slice is diagnostic, not primary.
qual=[r for r in unique.values() if r['metrics']['rl']['full-3']>=.95 and r['metrics']['rl_noise']['full-3']>=.95 and r['metrics']['rl']['majority']<=.8]
qce=[r for r in unique.values() if r['metrics']['ce']['full-3']>=.95 and r['metrics']['ce_noise']['full-3']>=.95 and r['metrics']['rl']['majority']<=.8]
if qual:md.append(line('RL native competent, nontrivial OOD',qual))
if qce:md.append(line('CE native competent, nontrivial OOD',qce))
md+=['','## Paired table-level deltas (all distinct)','', '| Method | Mean pp | Median pp | Improve >5 pp | Worse >5 pp |','|---|---:|---:|---:|---:|']
for a,b in [('rl','rl_noise'),('ce','ce_noise')]:
 d=np.array([r['metrics'][b]['irregular-256']-r['metrics'][a]['irregular-256'] for r in unique.values()]);md.append(f'| {b} - {a} | {100*d.mean():.2f} | {100*np.median(d):.2f} | {sum(d>.05)} | {sum(d<-.05)} |')
md+=['','## Descriptive correlations (not causal)','', 'Pearson correlation between table-scale noise gain and realized property; cardinality confounds all pooled properties. Report within-cardinality correlations only where variance exists.','', '| Cardinality | Property | RL gain r | CE gain r |','|---|---|---:|---:|']
for C in (0,2,3,4,8,16,32):
 rows0=[r for r in unique.values() if C==0 or r['properties']['cardinality']==C]
 for prop in ('associativity','idempotence','commutative','output_entropy'):
  x=np.array([r['properties'][prop] for r in rows0],float);vals=[]
  for a,b in [('rl','rl_noise'),('ce','ce_noise')]:
   y=np.array([r['metrics'][b]['irregular-256']-r['metrics'][a]['irregular-256'] for r in rows0]);vals.append(f'{np.corrcoef(x,y)[0,1]:.3f}' if x.std()>0 and y.std()>0 else 'n/a')
  md.append(f'| {C or "all"} | {prop} | {vals[0]} | {vals[1]} |')
if any(r['width']>16 for r in rows):
 md+=['','## High-cardinality width follow-up','', '| Bank | Tables | Native RL | Native noise RL | Native CE | Native noise CE | OOD RL | OOD noise RL | OOD CE | OOD noise CE | OOD majority |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 ids={r['id'] for r in rows if r['width']>16}
 for C in (8,16,32):
  for w in (16,32,64):md.append(line(f'C={C}, H={w}',[r for r in rows if r['id'] in ids and r['width']==w and r['properties']['cardinality']==C]))
md+=['','The JSON aggregate contains complete table values, properties, width, seed-averaged metrics at every evaluated size, parameter counts and estimated main recurrent matrix FLOPs. FLOPs omit pointwise nonlinearities, sampling, readout and data generation; measured node-ticks are retained in raw records.']
(ROOT/'RESULTS.md').write_text('\n'.join(md)+'\n');(ROOT/'table_summary.json').write_text(json.dumps(rows,indent=2)+'\n')
print('\n'.join(md[:24]))
