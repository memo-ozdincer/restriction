import argparse,json
from pathlib import Path
import numpy as np
import run

def audit(path):
    records=[json.loads(f.read_text()) for f in sorted(Path(path).glob('*.json')) if f.name!='summary.json']
    assert len(records)==16
    data={(r['config']['mode'],r['config']['seed']):r for r in records};assert len(data)==16
    env=run.make_env();maxdiff=0.
    for seed in (42,43,44,45):
        group=[data[m,seed] for m in run.MODES]
        for key in ('initial_hash','fork_hash','calibrated_logit_sigma'):
            assert len({r[key] for r in group})==1,(seed,key)
        for r in group:
            c=r['config'];s=r['counts'];n=c['updates']*c['batch']*c['groups']
            assert s['episodes']==n and s['padded_actions']==n*c['horizon']
            assert s['forward_ticks']==s['backward_ticks']==n*c['horizon']*6
            assert 0<=s['wins']<=n and s['active_actions']<=s['padded_actions']
            w={k:np.asarray(v,'f') for k,v in r['weights'].items()}
            replay=run.evaluate(w,env)
            for panel,d in replay.items():
                for key,v in d.items():
                    delta=float(np.max(np.abs(np.asarray(v)-np.asarray(r['eval'][panel][key]))))
                    maxdiff=max(maxdiff,delta);assert delta<2e-6
    out={}
    for mode in run.MODES:
        out[mode]={}
        for panel,d in records[0]['eval'].items():
            out[mode][panel]={key:dict(mean=float(np.mean([data[mode,s]['eval'][panel][key] for s in (42,43,44,45)])),
                                       per_seed=[data[mode,s]['eval'][panel][key] for s in (42,43,44,45)])
                              for key in ('1-6','7-12','13-21')}
        print(mode,{k:{dist:round(v['mean'],4) for dist,v in out[mode][k].items()} for k in ('6-12','12-12','18-12','6-24','12-24','18-24')})
    print('All paired forks, budgets and exact finite-horizon policy evaluations match; max diff',maxdiff)
    Path(path,'summary.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path');audit(p.parse_args().path)
