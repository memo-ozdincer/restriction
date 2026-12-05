"""Fixed thresholds as registered in PLAN.md before creating native test outcomes."""
import json
from pathlib import Path
import numpy as np

TICKS=(12,18,24,32)


def avg(x):return float(np.mean(x))


def analyze():
    inv=json.loads(Path('inventory.json').read_text());rows=[]
    for name,info in sorted(inv.items()):
        with np.load(Path('predictions')/(name+'.npz')) as p,np.load(Path('outcomes')/(name+'.npz')) as o:
            q=o['base'].prod(axis=-1); early=o['earlier'].prod(axis=-1); change=o['far'].prod(axis=-1)-q
            def greedy(arm):
                vals=o[arm]
                decisions=np.where(vals==.5,o['action_order'][None,:,:]==0,vals>.5)
                return np.mean(decisions.all(axis=-1),axis=-1)
            for i,t in enumerate(TICKS):
                cd=p['cal_delta'][i]
                baselines={'zero':0,'topology':-np.median(abs(cd)),
                           'empirical':avg(cd),'time':early[i]-q[i]}
                dist=abs(q[i,:,None]-p['cal_prior'][i])+abs((early[i]-q[i])[:,None]-p['cal_slope'][i])
                baselines['nearest']=cd[dist.argmin(axis=1)]
                preds={**baselines,'mechanism':p['forecast'][i]}
                rows.append(dict(name=name,seed=info['seed'],tick=t,
                                 predicted=avg(p['forecast'][i]),actual=avg(change[i]),
                                 means={v:avg(o[v][i].prod(axis=-1)) for v in ('base','far','decoy','reverse','perm')},
                                 branch={v:o[v][i].mean(axis=0).tolist() for v in ('base','far','decoy','reverse')},
                                 greedy={v:float(greedy(v)[i]) for v in ('base','far','decoy','reverse')},
                                 mae={k:avg(abs(change[i]-v)) for k,v in preds.items()},
                                 short=avg(o['short'].prod(axis=-1)),fixture_cost=int(p['cost']),
                                 calibration_cost=int(p['behavior_cost']),cal_n=int(p['cal_n']),
                                 native_test_cost=int(o['active_native_node_ticks'])))
    held=[r for r in rows if r['seed'] not in (42,44) and r['name'].endswith('-post')]
    def macro(rr,f):
        ids=sorted({r['seed'] for r in rr})
        return avg([avg([f(r) for r in rr if r['seed']==s]) for s in ids]) if ids else None
    classes={}
    for sg,k in [(1,'help'),(-1,'hurt')]:
        rr=[r for r in held if sg*r['predicted']>=.05]
        classes[k]={'n':len(rr),'seeds':sorted({r['seed'] for r in rr}),'actual':macro(rr,lambda r:r['actual']),
                    'prediction':macro(rr,lambda r:r['predicted'])}
    mae={m:macro(held,lambda r:r['mae'][m]) for m in held[0]['mae']}
    best=min(v for m,v in mae.items() if m!='mechanism')
    prior={(r['name'],r['tick']):r for r in rows}
    flips=[]
    for r in held:
        before=prior[r['name'][:-4]+'pre',r['tick']]
        a=r['actual']-before['actual'];p=r['predicted']-before['predicted']
        if abs(a)>=.05 and abs(p)>=.05 and a*p>0:
            flips.append(dict(name=r['name'],seed=r['seed'],tick=r['tick'],actual=a,predicted=p))
    gates=dict(two_classes=all(len(x['seeds'])>=2 for x in classes.values()),
               effect_sizes=all(x['actual'] is not None for x in classes.values()) and
                   classes['help']['actual']>=.05 and classes['hurt']['actual']<=-.05,
               mae=mae['mechanism']<=.9*best,
               historical_effect=len({r['seed'] for r in flips})>=2)
    result=dict(rows=len(rows),held_cells=len(held),classes=classes,mae=mae,
                differences=flips,gates=gates,advance=all(gates.values()),
                ambiguous=len(held)-sum(x['n'] for x in classes.values()))
    Path('cells.json').write_text(json.dumps(rows,indent=1))
    Path('decision.json').write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k!='differences'}),flush=True)


if __name__=='__main__':analyze()
