import collections,json,hashlib
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent;P=R.parent
files=list((P/'results').glob('*.json'))+list((P/'stateless/results').glob('*.json'));src={f.name:f for f in files};rows=[]
for f in (R/'results').glob('*.json'):
 r=json.loads(f.read_text());assert r['source_sha256']==hashlib.sha256(src[f.name].read_bytes()).hexdigest()
 rows.append(r)
assert len(rows)==240,len(rows)
for line in (R/'remote_sources.sha256').read_text().splitlines():
 h,f=line.split()
 p=src[Path(f).name] if f.startswith('policies/') else R/f
 assert hashlib.sha256(p.read_bytes()).hexdigest()==h,(f,h)
groups=collections.defaultdict(list)
for r in rows:groups[r['domain'],r['kind'],r['mode']].append(r)
for d in ('nand','mixed_min_rps'):
 for t in [r for r in rows if r['domain']==d][0]['eval']:
  assert len({r['eval'][t]['bank_sha256'] for r in rows if r['domain']==d})==1
def v(r,k,m):
 z=r['eval'][k];a=z[m]
 return 100*(a if m in ('gate_expected','output_expected') else a/z['gate_count'] if m=='gate_correct' else a/(z['n']/2) if m=='pair_both' else a/z['n'])
def avg(z,k,m):return f'{np.mean([v(r,k,m) for r in z]):.2f}'
md=['# Frozen architecture long-DAG and arithmetic battery','',
'Every endpoint, no filtering or retraining. All weights and bank/source hashes audited. Exact all-gate accuracy is the fraction of cases with every internal greedy output right. Mean expected accuracy is the average correct-class probability over individual internal gates, not stochastic whole-program success.',
'', '## NAND','',
'| Cell | Objective | 8-bit exact product | 8-bit all gates exact | 8-bit mean gate expected | Depth100 DAG all gates exact | DAG mean gate expected | Models perfect on both whole graphs |',
'|---|---|---:|---:|---:|---:|---:|---:|']
for k in ('tanh','sign','gru','lstm','stateless'):
 for m in ('fixed','noise30','ce','ce_noise'):
  z=groups['nand',k,m]
  n=sum(v(r,'mul8','all_gates')==100 and v(r,'dag10000-d100','all_gates')==100 for r in z)
  md.append(f'| {k} | {m} | {avg(z,"mul8","output_correct")} | {avg(z,"mul8","all_gates")} | {avg(z,"mul8","gate_expected")} | {avg(z,"dag10000-d100","all_gates")} | {avg(z,"dag10000-d100","gate_expected")} | {n}/6 |')
md+=['','## Mixed MIN/RPS','',
'Fully reachable mixed depth67 DAG has natural uniform leaf/operator input bank; root distribution may be imbalanced (reported below). Structured depth15 bank balances exact root classes. Counterfactual pair success requires both changed and original root correct.',
'',
'| Cell | Objective | Depth67 all gates exact | Depth67 mean gate expected | Structured balanced root | Structured mean root expected | Structured all gates exact | Structured flip both |',
'|---|---|---:|---:|---:|---:|---:|---:|']
for k in ('tanh','sign','gru','lstm','stateless'):
 for m in ('fixed','noise30','ce','ce_noise'):
  z=groups['mixed_min_rps',k,m]
  md.append(f'| {k} | {m} | {avg(z,"mixed-dag64","all_gates")} | {avg(z,"mixed-dag64","gate_expected")} | {avg(z,"structured-balanced","output_correct")} | {avg(z,"structured-balanced","output_expected")} | {avg(z,"structured-balanced","all_gates")} | {avg(z,"flip-structured","pair_both")} |')
r=groups['mixed_min_rps','tanh','fixed'][0]
md+=['','Long mixed root label histogram: '+str(r['eval']['mixed-dag64']['labels'])+'. All-gate scoring includes the entire reachable graph. Balanced structured label histogram: '+str(r['eval']['structured-balanced']['labels'])+'.', '', 'All cells use same 2(D+1) inference horizon, no noise; all gates receive same trained root readout. Frozen arithmetic circuit/reference labels independently agree. No claim of autonomous algorithm invention.']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n');print('\n'.join(md))
