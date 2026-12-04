import argparse,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--results',type=Path,default=P/'results');ap.add_argument('--out',type=Path,default=P/'summary.json');a=ap.parse_args()
M=('frozen','clean','noise')
data={m:json.loads((a.results/f'{m}.json').read_text()) for m in M}
f=data['frozen'];assert all(d['bank_hash']==f['bank_hash'] and d['ids']==f['ids'] and d['direction_hashes']==f['direction_hashes'] for d in data.values())
pre={m:np.asarray(data[m]['pre_errors'])==0 for m in M}
eligible=np.logical_and.reduce(list(pre.values()))
qualified=all(int(x.sum())>=26 for x in pre.values()) and int(eligible.sum())>=24
out={'native_pre_correct':{m:int(x.sum()) for m,x in pre.items()},'N':len(eligible),'shared_pre_correct':int(eligible.sum()),'shared_ids':np.asarray(f['ids'])[eligible].tolist(),'qualified':qualified,'arms':{},'comparisons':{}}
for m in M:
 d=data[m];out['arms'][m]={}
 for arm,rows in d['arms'].items():
    e=np.array([r['errors'] for r in rows]);assert e.shape==(len(eligible),65)
    assert [r['case'] for r in rows]==list(range(len(eligible)))
    # For control 0 perturb, verify direct output equals pre-boundary.
    if arm=='relative-0.0':assert np.array_equal(e[:,0],d['pre_errors'])
    def met(mask):
        ep=e[mask]
        persist=np.all(ep[:,16:]==0,axis=1)
        return dict(N=int(mask.sum()),at0=int((ep[:,0]==0).sum()),at1=int((ep[:,1]==0).sum()),at4=int((ep[:,4]==0).sum()),at16=int((ep[:,16]==0).sum()),at64=int((ep[:,64]==0).sum()),persist16_64=int(persist.sum()),median_errors0=float(np.median(ep[:,0])) if mask.any() else None,errors_curve=ep.sum(0).tolist(),exact_curve=(ep==0).sum(0).tolist())
    q=np.asarray([r['relative_l2'] for r in rows]);ar=np.asarray([r['absolute_rms'] for r in rows])
    if arm.startswith('relative-'):assert np.max(np.abs(q-float(arm[9:])))<1e-5,(arm,q)
    else:assert np.max(np.abs(ar-float(arm[9:])))<1e-5,(arm,ar)
    out['arms'][m][arm]=dict(full=met(np.ones(len(eligible),bool)),common=met(eligible),relative_mean=float(q.mean()),absolute_rms_mean=float(ar.mean()))
for arm in f['arms']:
 def persistent(m):
    rows=data[m]['arms'][arm];return np.all(np.array([r['errors'] for r in rows])[:,16:]==0,axis=1)[eligible]
 c,n=persistent('clean'),persistent('noise')
 out['comparisons'][arm]=dict(noise_gain=float((n.sum()-c.sum())/len(n)) if len(n) else None,noise_only=int((n&~c).sum()),clean_only=int((c&~n).sum()))
if qualified:
 print('common correct',eligible.sum(),'/' ,len(eligible))
else:print('unqualified',out['native_pre_correct'],eligible.sum())
for arm in f['arms']:
 print(arm,'persistent 16-64',*[out['arms'][m][arm]['common']['persist16_64'] for m in M],out['comparisons'][arm])
p=out['comparisons'];clean=native=out['arms']['noise']['relative-0.0']['common']['persist16_64'];advance=qualified and clean==int(eligible.sum()) and any(p[k]['noise_gain']>=.15 for k in ('relative-0.5','relative-1.0')) and any(p[k]['noise_gain']>0 for k in ('absolute-0.025','absolute-0.05'))
out['status']='ADVANCE' if advance else ('NO_ADVANCE' if qualified else 'UNQUALIFIED')
a.out.write_text(json.dumps(out,indent=2)+'\n')
