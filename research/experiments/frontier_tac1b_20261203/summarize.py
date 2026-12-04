"""Adjudicate locked finite LR/iteration frontier. No selected model claim."""
from pathlib import Path
import json,sys,csv
import numpy as np
p=Path(sys.argv[1]);r=p/'results';arms={f.parent.name:json.loads(f.read_text()) for f in sorted(r.glob('*/report.json'))}
assert len(arms)==30
base=next(iter(arms.values()))['metrics']['0']
assert all(x['metrics']['0']==base and len(x['metrics'])==161 for x in arms.values())
pts=[]
for name,a in arms.items():
    displacement=np.r_[0,np.cumsum([x['update_norm'] for x in a['history']])]
    for k,z in a['metrics'].items():
        step=int(k);q=np.asarray(z['test']['per_root_q'])
        pts.append(dict(arm=name,mode=a['mode'],scale=a['lr_scale'],step=step,rare=z['test']['mean'],broad=z['all']['mean'],pass32=float(np.mean(1-(1-q)**32)),greedy=z['test']['greedy_exact'],q90=z['test']['q90'],distance_travelled=float(displacement[step]),update_norm=float(a['history'][step-1]['update_norm']) if step else 0.))
def envelope(threshold,fin=False):
    e={}
    for m in ('pos_anchor','signed_anchor','rft_anchor'):
        cand=[x for x in pts if x['mode']==m and x['broad']>=threshold and (not fin or x['step']==160)]
        e[m]=max(cand,key=lambda x:(x['rare'],x['broad'])) if cand else None
    return e
out={}
for threshold in (.968,.975):
    out[str(threshold)]={'all_steps':envelope(threshold),'final_only':envelope(threshold,True)}
adv=[]
for k,e in out.items():
    s=e['all_steps']['signed_anchor']; c=[e['all_steps'][x] for x in ['pos_anchor','rft_anchor']]
    adv.append(all(s and x and s['rare']>=x['rare']+.05 for x in c))
verdict='ADVANCE' if all(adv) else 'CULL_OFFLINE_NEGATIVE_GRADIENT_SUPERIORITY'
out.update(verdict=verdict,base=dict(rare=base['test']['mean'],broad=base['all']['mean']))
(p/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
with (p/'all_points.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=pts[0].keys());w.writeheader();w.writerows(pts)
print(json.dumps(out,indent=2))
