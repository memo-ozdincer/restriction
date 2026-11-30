"""Frozen reload; compare deterministic outputs across AMD and Apple.
Sensitive trajectories may diverge, which is a measured result, not a failure
to be silently tolerated. Keep every discrepancy and both summary values.
"""
import json
from pathlib import Path
import numpy as np
import run,prior_train as prior
here=Path(__file__).resolve().parent
out={};count=0
for f in sorted((here/'results').glob('*.json')):
    if f.name=='summary.json':continue
    r=json.loads(f.read_text()); w={k:np.array(v,'f') for k,v in r['weights'].items()}
    row={}
    for key,stress in [('main',False),('stress',True)]:
        b=prior.banks(r['config']['eval_n'],stress)
        a=run.measure(w,b,True)
        d={}
        for c in ('fresh','stale6'):
            obs=a[c]; ref=r[key][c]
            curve_a=np.array(obs['mean_correct_by_tick'])
            curve_b=np.array(ref['mean_correct_by_tick'])
            d[c]={'max_mean_curve_abs_delta':float(np.max(np.abs(curve_a-curve_b))),
                  'late_fraction_local':obs['late']['persistent_fraction'],
                  'late_fraction_remote':ref['late']['persistent_fraction'],
                  'early_fraction_local':obs['repeated_reversal_fraction'],
                  'early_fraction_remote':ref['repeated_reversal_fraction']}
        diff=[]
        for split in a['episodes']:
            for t in a['episodes'][split]:
                z=a['episodes'][split][t]; q=r[key]['episodes'][split][t]
                diff.append({'split':split,'ticks':int(t),'local_wins':z['wins'],'remote_wins':q['wins'],'prob_abs_delta':abs(z['exact_mean_success']-q['exact_mean_success'])})
                count+=1
        d['episodes']=diff;row[key]=d
    out[f.stem]=row
(here/'replay.json').write_text(json.dumps({'checked_episode_panels':count,'policies':out},indent=2)+'\n')
print('Re-evaluated',len(out),'policies,',count,'episode panels')
