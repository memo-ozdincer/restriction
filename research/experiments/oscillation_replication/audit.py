"""Pairing, exact accounting, frozen output replay and historical checkpoint comparisons."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import run, prior_train as prior
def main():
    p=argparse.ArgumentParser();p.add_argument('path');p.add_argument('--partial',action='store_true')
    p.add_argument('--historical',type=Path);a=p.parse_args();root=Path(a.path)
    rows=[json.loads(f.read_text()) for f in sorted(root.glob('*.json')) if f.name!='summary.json']
    if not a.partial: assert len(rows)==29
    seen=set();groups={};by_mode={};historical=[]
    for x in rows:
        c=x['config'];key=(x['seed'],c['offset'],c['mode']);assert key not in seen;seen.add(key)
        count=x['counts'];n=c['updates']*c['batch']*c['groups']
        assert count['attempts']==n and count['active_ticks']==count['backward_ticks']==n*24
        assert sum(x['boundary_hist'])==n*2
        assert x['source_sha256']==hashlib.sha256((Path(__file__).parent/'checkpoints'/f"hidden_noise-{x['seed']}.json").read_bytes()).hexdigest()
        groups.setdefault(key[:2],[]).append(x);
        if key[1]==1000 or a.partial:by_mode.setdefault(key[2],[]).append(x)
        if a.historical and key[1]==0 and key[2] in ('ordinary12','replan','replan_interrupt'):
            old=json.loads((a.historical/f'{key[2]}-{key[0]}.json').read_text())
            delta=max(float(np.max(np.abs(np.array(old['weights'][k])-np.array(v)))) for k,v in x['weights'].items())
            historical.append({'mode':key[2],'seed':key[0],'max_abs_weight_delta':delta,'matched_training_wins':count['wins']==old['counts']['wins'],'exact_weights':delta==0})
    for key,group in groups.items():
        assert len({x['init_hash'] for x in group})==1
        assert len({json.dumps(x['history'][0],sort_keys=True) for x in group})==1
        assert len({x['counts']['changed_observations_proposed'] for x in group})==1
        if not a.partial:assert len(group)==(1 if key[1]==0 else 7)
    summary={}
    for mode,xx in by_mode.items():
        summary[mode]={}
        for bank in ('main','stress'):
            m={}
            for context in ('fresh','stale6'):
                m[context]={k:[x[bank][context][k] for x in xx] for k in ('strong_reversal_fraction','repeated_reversal_fraction','mean_hysteresis_crossings','mean_correct')}
                m[context]['late_persistent_fraction']=[x[bank][context]['late']['persistent_fraction'] for x in xx]
                m[context]['means']={k:float(np.mean(v)) for k,v in m[context].items()}
            m['native']={k:{str(t):float(np.mean([x[bank]['episodes'][k][str(t)]['exact_mean_success'] for x in xx])) for t in (6,12,18)} for k in ('same','long','longer','deeper')}
            summary[mode][bank]=m
        print(mode,summary[mode]['main']['fresh']['means'],summary[mode]['stress']['fresh']['means'])
    out={'summary':summary,'historical_comparison':historical}
    (root/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
    print('Audited',len(rows),'rows, historical comparisons',len(historical))
if __name__=='__main__':main()
