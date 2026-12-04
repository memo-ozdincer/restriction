"""Locked metrics from each completed arm; do not choose checkpoints by OOD."""
import argparse,gzip,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
MODES=('ordinary','progressive','noise','combined','gain')
a=argparse.ArgumentParser();a.add_argument('--results',type=Path,default=P/'results');a.add_argument('--out',type=Path,default=P/'summary.json');a=a.parse_args()
out={'arms':{},'comparisons':{},'equal_update_secondary':{}}
bank={};initial=None
def panel_metrics(w,panels):
    c,p=[x for x in panels if x['width']==w]
    assert c['perturbed']==False and p['perturbed']==True
    e,ep=[np.asarray(v['case_errors']) for v in (c,p)]
    assert e.shape==ep.shape==(c['N'],c['horizon'])
    assert np.array_equal((e==0).sum(0),c['exact'])
    assert np.array_equal(e.sum(0),c['errors'])
    assert np.array_equal((ep==0).sum(0),p['exact'])
    assert np.array_equal(ep.sum(0),p['errors'])
    t=c['perturb_after_tick'];assert t==p['perturb_after_tick']
    assert np.array_equal(e[:,:t],ep[:,:t]),'clean/noisy prefix mismatch'
    for v,arr in [(c,e),(p,ep)]:
        old=[]
        for row in arr:
            bad=np.flatnonzero(row)
            old.append(None if len(bad) and bad[-1]==v['horizon']-1 else int(bad[-1]+2) if len(bad) else 1)
        assert old==v['first_persistent']
    assert c['bank_hash']==p['bank_hash']
    if w in bank:assert bank[w]==c['bank_hash']
    else:bank[w]=c['bank_hash']
    pre=e[:,t-1]==0
    recover=(ep[:,-1]==0)&pre
    pf=np.array([c['horizon']+1 if v is None else v for v in c['first_persistent']])
    pp=np.array([p['horizon']+1 if v is None else v for v in p['first_persistent']])
    return dict(w=w,N=c['N'],bank_hash=c['bank_hash'],horizon=c['horizon'],exact30=int((e[:,29]==0).sum()) if c['horizon']>=30 else None,exact237=int((e[:,236]==0).sum()) if c['horizon']>=237 else None,exact512=int((e[:,511]==0).sum()) if c['horizon']>=512 else None,final=int((e[:,-1]==0).sum()),perturbed_final=int((ep[:,-1]==0).sum()),pre_correct=int(pre.sum()),recovered_pre_correct=int(recover.sum()),clean_final_of_pre_correct=int(((e[:,-1]==0)&pre).sum()),initial_perturb_break=int(((ep[:,t]!=0)&pre).sum()),perturb_recovered_among_broken=int(((ep[:,t]!=0)&recover).sum()),median_persistent_capped=float(np.median(pf)),mean_persistent_capped=float(np.mean(pf)),perturbed_median_persistent_capped=float(np.median(pp)),max_persistent=max(pf.tolist()),mean_errors_final=float(e[:,-1].mean()),first_persistent=c['first_persistent'])
for mode in MODES:
    p=a.results/mode
    if not (p/'train.json').exists() or not (p/'final-eval.json.gz').exists():
        failed_log=a.results/f'{mode}.train.log'
        if failed_log.exists() and 'assert torch.isfinite(loss)' in failed_log.read_text():
            out['arms'][mode]={'status':'FAILED_NONFINITE_LOSS','log':str(failed_log.name)}
        else:out['arms'][mode]={'status':'INCOMPLETE'}
        continue
    tr=json.loads((p/'train.json').read_text());ev=json.load(gzip.open(p/'final-eval.json.gz','rt'))
    assert tr['mode']==ev['mode']==mode and tr['final']==ev['weights']
    if initial is None:initial=tr['initial']
    assert initial==tr['initial']
    panels={str(w):panel_metrics(w,ev['panels']) for w in (32,128,512,1024)}
    q=panels['32']['exact30']/panels['32']['N']
    out['arms'][mode]=dict(status='QUALIFIED' if q>=.8 else 'UNQUALIFIED',native_exact30=q,updates=tr['updates'],samples=tr['samples'],work_fraction=tr['work_per_bit']/tr['work_budget_per_bit'],active_mac_proxy=tr['active_mac_proxy'],counts=tr['counts'],wall=tr['wall'],initial=tr['initial'],final=tr['final'],panels=panels)
    if (p/'step1200-eval.json.gz').exists():
        ev=json.load(gzip.open(p/'step1200-eval.json.gz','rt'))
        out['equal_update_secondary'][mode]={str(w):panel_metrics(w,ev['panels']) for w in (32,128,512,1024)}
c,d=[out['arms'][m] for m in ('progressive','combined')]
if c['status']==d['status']=='QUALIFIED':
    cp,dp=[r['panels']['512'] for r in (c,d)]
    n=cp['N'];exact_gain=(dp['exact237']-cp['exact237'])/n
    final_loss=(cp['final']-dp['final'])/n
    speed_gain=1-dp['median_persistent_capped']/cp['median_persistent_capped']
    qualify=(exact_gain>.10 or speed_gain>=.15) and final_loss<.02
    out['comparisons']['progressive_vs_combined']=dict(exact237_gain=exact_gain,final_loss=final_loss,median_persistent_capped_speed_gain=speed_gain,status='ADVANCE' if qualify else 'NO_ADVANCE')
else:
    out['comparisons']['progressive_vs_combined']={'status':'NO_ADVANCE_RECIPE_NONFINITE' if d['status']=='FAILED_NONFINITE_LOSS' else 'UNQUALIFIED'}
a.out.write_text(json.dumps(out,indent=2)+'\n')
for m,p in out['arms'].items():
    print(m,p['status'],p.get('native_exact30'),p.get('updates'),p.get('work_fraction'))
    if 'panels' in p:
        for w,k in p['panels'].items(): print(' ',w,k['N'],k['exact237'],k['final'],k['median_persistent_capped'],k['perturbed_final'],k['recovered_pre_correct'],k['pre_correct'])
print(out['comparisons'])
