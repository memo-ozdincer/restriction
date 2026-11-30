import json,statistics
from pathlib import Path
P=Path(__file__).parent/'results'
ds=[json.loads((P/f'seed{s}.json').read_text()) for s in (42,43,44,45)]
arms=['ordinary','branch','branch-full-norm','adaptive','adaptive-full-norm']
summary={}
for arm in arms:
 out={}
 for stage in ('switch','then-ordinary'):
  ss=[d['arms'][arm+'-'+stage] for d in ds];q={}
  for label in ('barrier','control','moderate'):
   z=[[r for r in x['evaluation'] if r['split']=='test' and r['label']==label] for x in ss]
   q[label]=dict(wins=sum(r['won'] for a in z for r in a),n=sum(r['n'] for a in z for r in a),per_seed=[sum(r['won'] for r in a) for a in z],entry=sum(r['escaped'] for a in z for r in a))
  q['totals']={k:sum(x['totals'].get(k,0) for x in ss) for k in ('padded_slots','active_calls','successes','mixed_groups','branch_episodes','branch_success','revival_mixed_groups','revisited_groups','newly_revived_states','unique_revival_states','prefix_gradient_tokens')}
  q['mean_depth']=sum(i*h[0] for x in ss for i,h in enumerate(x['totals']['depth_histogram']))/max(1,sum(h[0] for x in ss for h in x['totals']['depth_histogram']))
  out[stage]=q
 summary[arm]=out
 print(arm,json.dumps(out))
(P/'summary.json').write_text(json.dumps(summary,indent=2))
