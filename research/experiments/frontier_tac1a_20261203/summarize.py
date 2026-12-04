"""Final locked-grid adjudication; no tuning or model selection."""
from pathlib import Path
import json,sys,math
import numpy as np
p=Path(sys.argv[1])
runs=[json.loads(f.read_text()) for f in sorted(p.glob('*/report.json'))]
assert len(runs)==15
base=runs[0]['metrics']['0']
assert all(r['metrics']['0']==base for r in runs)
floor=base['all']['mean']-.02
def extract(r):
    m=r['metrics']['160'];h=r['history'];q=np.array(m['test']['per_root_q'])
    return dict(mode=r['mode'],lr_scale=r['lr_scale'],rare_q=m['test']['mean'],rare_greedy=m['test']['greedy_exact'],rare_n=m['test']['n'],rare_pass32=float(np.mean(1-(1-q)**32)),rare_pass128=float(np.mean(1-(1-q)**128)),all_q=m['all']['mean'],all_delta=m['all']['mean']-base['all']['mean'],all_greedy=m['all']['greedy_exact'],eligible=m['all']['mean']>=floor,gold_q=m['gold']['mean'],training_competence_base=r['training_competence_baseline'],training_competence_final=h[-1]['training_competence'],training_competence_min=min(x['training_competence'] for x in h),training_competence_max=max(x['training_competence'] for x in h),training_competence_closure_rows=r['training_competence_closure_rows'],update_norm_sum=sum(x['update_norm'] for x in h),max_update_norm=max(x['update_norm'] for x in h),wall=r['wall'])
rows=[extract(r) for r in runs]
best={m:max((x['rare_q'] for x in rows if x['eligible'] and x['mode']==m),default=None) for m in ('pos_anchor','signed_anchor','rft_anchor')}
if any(v is None for v in best.values()): verdict='NO_PASS_MISSING_ELIGIBLE_COMPARATOR_OR_SIGNED'
elif best['signed_anchor']>=max(best['pos_anchor'],best['rft_anchor'])+.05:verdict='ADVANCE_OFFLINE_SIGNED'
elif best['signed_anchor']<=max(best['pos_anchor'],best['rft_anchor']):verdict='CULL_OFFLINE_SIGNED'
else:verdict='NO_ADVANCE_MARGINAL'
out=dict(base=base,floor=floor,best_eligible=best,verdict=verdict,rows=rows)
(p/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
print('baseline',base['test']['mean'],base['all']['mean'],'floor',floor)
for x in rows:print(x['mode'],x['lr_scale'],round(100*x['rare_q'],4),round(100*x['all_q'],4),x['eligible'],round(100*x['training_competence_final'],4),round(x['update_norm_sum'],4))
print(best,verdict)
