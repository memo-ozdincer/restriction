"""Fixed PLAN gate, full archived raw-score parity, and root-level descriptive audit."""
import json
import numpy as np
from pathlib import Path
p=Path(__file__).parent
old=p.parent/'frontier_tac_projection_validation_20261203'/'results'
keys=('frozen','zero_native_1','zero_native_11','zero_mpos_1','zero_mpos_11')
roots=('rare_ids','training_ids','nontraining_ids','gradient_basis_roots','anchor_closure','nonanchor_ids','strict_nontraining_ids')
out=[]
for s in ('s1_pre5','s1_pre15','s1_pre25','s1_pre35','s3_pre5'):
    r=json.load(open(p/'results'/s/'records.json'))
    historic=json.load(open(old/s/'records.json'))
    assert all(r['auth'][k]==historic['auth'][k] for k in ('pre_hash','m_hash','v_hash','final_hash')),s
    a=np.load(p/'results'/s/'root_trajectories.npz')
    b=np.load(old/s/'root_trajectories.npz')
    parity={k:bool(np.array_equal(a[k],b[k])) for k in list(roots)+[f'{k}_{suffix}' for k in keys for suffix in ('q','greedy')]}
    assert all(parity.values()),(s,parity)
    cs={c['name']:c for c in r['conditions']}
    ref=cs['frozen']
    assert ref['nonanchor_q']>=.91,s
    m={}
    for name,c in cs.items():
        rr=a['rare_ids']
        m[name]={'rare_pp':100*(c['rare_q']-ref['rare_q']),'broad_pp':100*(c['nonanchor_q']-ref['nonanchor_q']),
                 'broad_unvisited_pp':100*(c['nontraining_q']-ref['nontraining_q']),
                 'norm':c['norm'],'rare_new_greedy':rr[(~a['frozen_greedy']&a[name+'_greedy'])[rr]].tolist(),
                 'rare_lost_greedy':rr[(a['frozen_greedy']&~a[name+'_greedy'])[rr]].tolist(),
                 'rare_new_q90':rr[((a['frozen_q']<.9)&(a[name+'_q']>=.9))[rr]].tolist(),
                 'nonanchor_new_greedy':c['nonanchor_greedy_gain'],'nonanchor_lost_greedy':c['nonanchor_greedy_lost']}
    gates={}
    for scenario,pos,neg in [('actual','zero_mpos_11','zero_mneg_11'),('norm_matched','zero_mpos_matched_11','zero_mneg_matched_11')]:
        pp,nn=m[pos],m[neg]
        gate={'positive_rare_gain':pp['rare_pp']>=.5,'negative_rare_le_25pct':nn['rare_pp']<=.25*pp['rare_pp'],
              'negative_broad_loss':nn['broad_pp']<=-.5,'negative_excess_broad_loss':nn['broad_pp']<=pp['broad_pp']-.5}
        gate['directional_only']=pp['rare_pp']>0 and nn['rare_pp']<pp['rare_pp'] and nn['broad_pp']<min(0,pp['broad_pp'])
        gate['pass']=all(v for k,v in gate.items() if k!='directional_only')
        gates[scenario]=gate
    out.append({'source':s,'parity':parity,'baseline':{'rare_q':ref['rare_q'],'nonanchor_q':ref['nonanchor_q']},
                'conditions':m,'gates':gates,'pass':all(g['pass'] for g in gates.values()),'mp_mn_dot':r['mp_mn_dot']})
summary={'checkpoints':out,'pass_count':sum(r['pass'] for r in out),'gate_pass':sum(r['pass'] for r in out)>=4}
(p/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
for r in out:
    print(r['source'],r['pass'],r['gates'])
    for name,c in r['conditions'].items():
        if name.endswith('_11'):
            print(' ',name, f"{c['rare_pp']:+.4f}/{c['broad_pp']:+.4f}",f"norm={c['norm']:.7f}",'greedy gains:',c['rare_new_greedy'],'lost:',c['rare_lost_greedy'])
print('GATE:',summary['pass_count'],'/5')
