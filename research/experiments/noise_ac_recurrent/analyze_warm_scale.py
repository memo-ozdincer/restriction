import json
from pathlib import Path
import numpy as np
D=Path(__file__).parent/'warm_scale_results'
r=[json.loads(p.read_text()) for p in D.glob('*.json') if p.name!='cap12_bank.json']
def score(e,h,label,key='win'):
 a=[v[key] for v in e[str(h)] if v['label']==label and v['split']=='test'];return np.mean(a) if a else np.nan
def trainmod(e,h):
 return np.mean([v['win'] for v in e[str(h)] if v['label']=='moderate' and v['split']=='train'])
def mean(vals):return float(np.mean(vals))
out=['# AC frozen scaling, time and initial-state robustness','','## Cap11: vary decision ticks and horizon','','All four independent models, no inference noise. Horizon is number of elementary moves; recurrent internal tick count per move is varied separately.','',
'| Arm | Ticks | Nonrep H32 | H64 | H128 | Train moderate H64 | Heldout moderate H64 | Random init first decision nonrep H64 |','|---|---:|---:|---:|---:|---:|---:|---:|']
for m in ('fork','ordinary','noise10','noise30','mlp'):
 for t in (1,3,6,12):
  es=[x['eval'] for x in r if x['cap']==11 and x['mode']==m and x['ticks']==t];assert len(es)==4
  vals=[mean([score(e,h,'nonrep') for e in es]) for h in (32,64,128)]+[mean([trainmod(e,64) for e in es]),mean([score(e,64,'moderate') for e in es])]
  rob=[]
  for e in es:
   roots={v['root'] for v in e['64'] if v['label']=='nonrep'};rob.append(mean([v['mean'] for v in e['robust'] if v['root'] in roots]))
  vals.append(mean(rob));out.append(f'| {m} | {t} | '+' | '.join(f'{100*v:.3f}%' for v in vals)+' |')
meta=json.loads((D/'cap12_bank.json').read_text())
out+=['','## Cap12 extrapolation','','Same trained weights, no training on new legal states. Additional total-length allowance but original encoder max word length10 enforced.']
if 'aborted' in meta:out+=['',f'Audit aborted at registered size bound: {meta["aborted"]}.']
else:
 out+=['',f'Graph {meta["meta"]["size"]:,} states, {meta["meta"]["new_barriers"]:,} new length11 barrier roots, {meta["meta"]["canonical_groups"]} canonical groups, {meta["meta"]["new_paired"]//2} matched pairs. New roots outside cap11 component, native path replay establishes reachability at cap12.','',
 '| Arm | Ticks | New barrier H64 | H128 | Matched controls H64 | Old heldout barrier H64 |','|---|---:|---:|---:|---:|---:|']
 for m in ('fork','ordinary','noise10','noise30','mlp'):
  for t in (3,6):
   es=[x['eval'] for x in r if x['cap']==12 and x['mode']==m and x['ticks']==t];assert len(es)==4
   vals=[mean([score(e,h,l) for e in es]) for h,l in ((64,'new_barrier'),(128,'new_barrier'),(64,'matched_control'),(64,'old_barrier'))]
   out.append(f'| {m} | {t} | '+' | '.join(f'{100*v:.3f}%' for v in vals)+' |')
(Path(__file__).parent/'WARM_SCALE_RESULTS.md').write_text('\n'.join(out)+'\n');print('\n'.join(out))
