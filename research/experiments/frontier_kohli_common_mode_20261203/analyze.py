"""Offline gate on locked fresh panel; no model inference."""
import json,pathlib
x=json.loads(pathlib.Path('result.json').read_text());rows=x.get('rows',[]);out={'native_correct':x.get('native_correct'),'elapsed':x['elapsed'],'work':x['work'],'fit_half_cos':x['fit'].get('half_cos'),'fit_delta_norm':x['fit'].get('delta_norm'),'arms':{},'qualified':False}
active=[r for r in rows if 'noop'in r.get('arms',{})];out['complete_families']=len(active)
if active:
 same=[(r,j) for r in active for j in [0,1,2,3] if r['native']['pred'][j][-1]==r['target'][j]];dif=[(r,j) for r in active for j in [0,1,4,5] if r['native']['pred'][j][-1]==r['target'][j]];joint=[(r,j) for r in active for j in [0,4] if all(r['native']['pred'][j+k][-1]==r['target'][j+k] for k in [0,1])]
 for arm in active[0]['arms']:
  f=lambda r,j:r['arms'][arm]['pred'][j][-1];c=lambda r,j:r['arms'][arm]['cf_gold'][j]
  out['arms'][arm]={'all_factual':sum(f(r,j)==r['target'][j] for r in active for j in range(6)),'all_cf':sum(f(r,j)==c(r,j) for r in active for j in range(6)),'all_n':6*len(active),'same_correct':sum(f(r,j)==r['target'][j] for r,j in same),'same_n':len(same),'different_cf':sum(f(r,j)==c(r,j) for r,j in dif),'different_n':len(dif),'joint_cf':sum(all(f(r,j+k)==c(r,j+k) for k in [0,1]) for r,j in joint),'joint_n':len(joint)}
 a=out['arms'];sf=lambda k:a[k]['same_correct']/a[k]['same_n'];df=lambda k:a[k]['different_cf']/a[k]['different_n'];jf=lambda k:a[k]['joint_cf']/a[k]['joint_n']
 out['qualified']=len(active)==24 and x['native_correct']>=137 and sf('same_age_same')>=.95 and df('same_age_different')>=.8
 out['gate']={}
 for k in ['delta','delta_norm']:
  control=['raw_different','norm_different','random_different','random_norm_different'];s=sf(k+'_same');d=df(k+'_different');j=jf(k+'_different');g={'same_rate':s,'different_rate':d,'joint_rate':j,'different_gain_vs_best_control':d-max(df(c) for c in control),'joint_gain_vs_best_control':j-max(jf(c) for c in control),'different_gap_to_best_positive':max(df('same_age_different'),df('input_positive'))-d,'joint_gap_to_best_positive':max(jf('same_age_different'),jf('input_positive'))-j};g['pass']=out['qualified'] and s>=.95 and g['different_gain_vs_best_control']>=.2 and g['joint_gain_vs_best_control']>=.2 and g['different_gap_to_best_positive']<=.05 and g['joint_gap_to_best_positive']<=.05;out['gate'][k]=g
pathlib.Path('summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
