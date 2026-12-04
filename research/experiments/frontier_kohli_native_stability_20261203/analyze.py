"""Offline exact summary; no model access."""
import json,collections,pathlib,statistics
x=json.loads(pathlib.Path('result.json').read_text());s={k:v for k,v in x.items() if k not in ['panels','official']};s['panels']={}
for depth,p in x['panels'].items():
 rows=p['rows'];q={k:v for k,v in p.items() if k!='rows'};q['prefix_final_correct']=sum(a[-1]==g for r in rows for a,g in zip(r['prefix_probe']['pred'],r['mid']));q['prefix_final_total']=3*len(rows);q['prefix_eligible_dual_native_wrong_actual']=sum(r['prefix_probe']['pred'][j][-1]!=g and all(r['native']['pred'][2*j+k][-1]==r['target'][2*j+k] for k in [0,1]) for r in rows for j,g in enumerate(r['mid']));q['max_causal_prefix_diff']=max(r['causal_prefix_max'] for r in rows);q['arms']={}
 for age in [str(int(depth)//2),'8']:
  actual=[r for r in rows if age in r.get('arms',{})];
  if not actual:continue
  a={};q['arms'][age]=a
  same_rows=[(r,j) for r in actual for j in [0,1,2,3] if r['native']['pred'][j][-1]==r['target'][j]];different_rows=[(r,j) for r in actual for j in [0,1,4,5] if r['native']['pred'][j][-1]==r['target'][j]]
  for name in actual[0]['arms'][age]:
   score=lambda r:r['arms'][age][name];pred=lambda r,j:score(r)['pred'][j][-1];cf=lambda r,j:score(r)['counterfactual_gold'][j]
   a[name]={'all_factual':sum(pred(r,j)==r['target'][j] for r in actual for j in range(6)),'all_n':6*len(actual),'same_factual':sum(pred(r,j)==r['target'][j] for r,j in same_rows),'same_n':len(same_rows),'different_cf':sum(pred(r,j)==cf(r,j) for r,j in different_rows),'different_n':len(different_rows),'all_cf':sum(pred(r,j)==cf(r,j) for r in actual for j in range(6)),'different_joint_cf':sum(all(pred(r,j+k)==cf(r,j+k) for k in [0,1]) for r in actual for j in [0,4]),'different_joint_n':2*len(actual),'mean_patch_displacement':statistics.mean(v for r in actual for v in score(r)['displacement'])}
  # Actual same state perturbation vs matched random, exact prospective thresholds.
  def sf(name):return a[name]['same_factual']/max(1,a[name]['same_n'])
  def df(name):return a[name]['different_cf']/max(1,a[name]['different_n'])
  a['_gate']={'same_loss_vs_native':sf('noop')-sf('same'),'same_loss_vs_random':sf('random_same')-sf('same'),'same_loss_norm_vs_native':sf('noop')-sf('same_norm'),'different_gain':df('different')-max(df('noop'),df('random_different')),'joint_cf_gain':a['different']['different_joint_cf']-max(a['noop']['different_joint_cf'],a['random_different']['different_joint_cf'])}
  v=a['_gate'];v['advance']=v['same_loss_vs_native']>=.2 and v['same_loss_vs_random']>=.2 and v['same_loss_norm_vs_native']>=.2 and v['different_gain']>=.2 and v['joint_cf_gain']>0
 s['panels'][depth]=q
pathlib.Path('summary.json').write_text(json.dumps(s,indent=2));print(json.dumps(s,indent=2))
