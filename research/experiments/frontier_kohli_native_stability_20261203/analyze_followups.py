"""Offline followup analysis; no model imports or inference."""
import json,pathlib,statistics

def analyze(data,rows):
 s={k:v for k,v in data.items() if k not in ['rows','panels']};s['n']=len(rows);s['max_prefix_invariance']=max(r['prefix_invariance_max'] for r in rows);s['arms']={}
 d=[(r,j) for r in rows for j in [0,1,4,5] if r['native']['pred'][j][-1]==r['target'][j]];a=[(r,j) for r in rows for j in [0,1,2,3] if r['native']['pred'][j][-1]==r['target'][j]];f=[(r,j) for r in rows for j in range(6)]
 for name in [*rows[0]['arms'],'input_positive']:
  arm=lambda r:r['input_positive'] if name=='input_positive' else r['arms'][name];p=lambda r,j,t=-1:arm(r)['pred'][j][t];cf=lambda r,j:arm(r)['counterfactual_gold'][j]
  s['arms'][name]={'all_factual':sum(p(r,j)==r['target'][j] for r,j in f),'all_n':len(f),'same_factual':sum(p(r,j)==r['target'][j] for r,j in a),'same_n':len(a),'different_factual':sum(p(r,j)==r['target'][j] for r,j in d),'different_counterfactual':sum(p(r,j)==cf(r,j) for r,j in d),'different_n':len(d),'dual_counterfactual':sum(all(p(r,j+k)==cf(r,j+k) for k in [0,1]) for r in rows for j in [0,4]),'dual_n':2*len(rows),'per_loop_factual':[sum(p(r,j,t)==r['target'][j] for r,j in d) for t in range(16)],'per_loop_counterfactual':[sum(p(r,j,t)==cf(r,j) for r,j in d) for t in range(16)]}
 return s
p=pathlib.Path('prefix_block_result.json');x=json.loads(p.read_text());q=analyze(x,x['panels']['4']['rows']);pathlib.Path('prefix_block_summary.json').write_text(json.dumps(q,indent=2))
p=pathlib.Path('reopen_result.json');x=json.loads(p.read_text());q=analyze(x,x['rows']);pathlib.Path('reopen_summary.json').write_text(json.dumps(q,indent=2))
