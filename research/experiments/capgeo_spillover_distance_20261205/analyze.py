"""Locked verdict and per-seed/per-policy trajectory summaries; runs on CPU cluster."""
import argparse,json
from pathlib import Path
import numpy as np
from run import TICKS,ARMS,A,B,digest
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();out=a.out
    h=json.loads((out/'predictions_pre_eval.json').read_text());assert len(h)==108
    assert all(digest(out/A/(name+'.json'))==sha for name,sha in h.items())
    panel=[];records=[];relabel=0;work={A:0,B:0}
    for name in sorted(h):
        cal=json.loads((out/A/(name+'.json')).read_text());ev=json.loads((out/B/(name+'.json')).read_text())
        assert cal['sha256']==ev['sha256'] and cal['board_sha256']!=ev['board_sha256']
        for tag,row in [(A,cal),(B,ev)]:work[tag]+=sum(v[1] for v in row['work'].values())
        relabel=max(relabel,ev['relabel_max_per_board'])
        rec=dict(name=name,seed=cal['seed'],cal=cal['predictions'],signal=cal['signal'],score=ev['outcomes'],greedy=ev['greedy'],conditional=ev['conditional'],relabel_max=ev['relabel_max_per_board'])
        records.append(rec)
        for t,tick in enumerate(TICKS):
            row=dict(name=name,seed=cal['seed'],tick=int(tick),pred={k:v[t] for k,v in cal['predictions'].items()})
            row.update({k:ev['outcomes'][k][t]-ev['outcomes']['base'][t] for k in ARMS if k!='base'})
            row['target_minus_irrelevant']=row['target']-row['irrelevant']
            row['cal_target_delta_by_junction']=[v[t] for v in cal['signal']['target_delay']]
            row['cal_decoy_delta_by_junction']=[v[t] for v in cal['signal']['decoy_delay']]
            row['actual_junction_delta']=[ev['conditional']['target'][j][t]-ev['conditional']['base'][j][t] for j in range(2)]
            panel.append(row)
    def mean(rows,key):return float(np.mean([r[key] for r in rows])) if rows else None
    def summarize(rows):
        pos=[r for r in rows if r['pred']['mechanistic']>=.05];neg=[r for r in rows if r['pred']['mechanistic']<=-.05]
        material=[r for r in rows if abs(r['target'])>=.05]
        def desc(set_):
            return dict(n=len(set_),seeds=sorted(set(r['seed'] for r in set_)),effects={k: mean(set_,k) for k in ('target','decoy','irrelevant','target_minus_irrelevant')},
                        correctly_signed=int(sum(np.sign(r['target'])==np.sign(r['pred']['mechanistic']) for r in set_)))
        def accuracies(set_):
            return {k:float(np.mean([np.sign(r['pred'][k])==np.sign(r['target']) for r in set_])) for k in rows[0]['pred']} if set_ else {}
        return dict(n=len(rows),positive=desc(pos),negative=desc(neg),material=desc(material),all_material_direction_accuracy=accuracies(material),
          all_target_gain_over5=sum(r['target']>=.05 for r in rows),all_target_loss_over5=sum(r['target']<=-.05 for r in rows),
          largest_gain=sorted(rows,key=lambda r:r['target'],reverse=True)[:10],largest_loss=sorted(rows,key=lambda r:r['target'])[:10])
    held=[r for r in panel if r['seed']!=42]
    s=summarize(held);positive=s['positive'];negative=s['negative'];acc=s['all_material_direction_accuracy']
    eligible=positive['n']>=5 and negative['n']>=5 and len(positive['seeds'])>=2 and len(negative['seeds'])>=2 and bool(acc)
    gates={'eligible':eligible,'relabel':relabel<=2e-6}
    if eligible:
        gates.update(opposite_positive=positive['effects']['target']>=.05 and positive['effects']['target_minus_irrelevant']>=.05,
                     opposite_negative=negative['effects']['target']<=-.05 and negative['effects']['target_minus_irrelevant']<=-.05,
                     accuracy=acc['mechanistic']>=.75,
                     rival_advantage=acc['mechanistic']-max(v for k,v in acc.items() if k!='mechanistic')>=.10)
    gates['pass']=all(gates.values())
    data=dict(gates=gates,heldout=s,development=summarize([r for r in panel if r['seed']==42]),by_seed={str(seed):summarize([r for r in panel if r['seed']==seed]) for seed in range(42,46)},
              relabel_max=relabel,work=work,records=records,panel=panel)
    (out/'summary.json').write_text(json.dumps(data,indent=2)+'\n')
    small={k:v for k,v in s.items() if k not in ('largest_gain','largest_loss')}
    print('GATES',gates);print('HOLDOUT',json.dumps(small,indent=2));print('WORK',work,'relabel_max',relabel)
    for tag in ('largest_gain','largest_loss'):
        print(tag)
        for r in s[tag][:4]:print(json.dumps(r))
if __name__=='__main__':main()
