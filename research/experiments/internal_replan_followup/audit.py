#!/usr/bin/env python3
"""Audit paired checkpoints, matched counts and critical final replay metrics."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import train,base


def audit(path,partial=False):
    root=Path(path);raws=[json.loads(p.read_text()) for p in sorted(root.glob('*.json')) if p.name!='summary.json']
    if not partial:assert len(raws)==24,len(raws)
    groups={};modes={}
    for x in raws:
        c=x['config'];seed=x['seed'];mode=c['mode'];N=c['updates']*c['batch']*c['groups'];count=x['counts']
        assert count['attempts']==N and count['active_ticks']==count['backward_ticks']==24*N
        assert 0<=count['wins']<=N
        src=Path(__file__).parent/'checkpoints'/f'hidden_noise-{seed}.json'
        assert hashlib.sha256(src.read_bytes()).hexdigest()==x['source_sha256']
        initial,_,_=train.load_weights(src);assert hashlib.sha256(b''.join(v.tobytes() for v in initial.values())).hexdigest()==x['init_hash']
        groups.setdefault(seed,[]).append(x);modes.setdefault(mode,[]).append(x)
        P={k:np.array(v,'f') for k,v in x['weights'].items()};main=train.banks(c['eval_n']);stress=train.banks(c['eval_n'],True)
        for bank,key in ((main,'after'),(stress,'stress')):
            for name,t in (('longer',6),('deeper',6),('long',18)):
                check=base.evaluate(P,bank[name],t);saved=x[key]['ordinary'][name][str(t)]
                assert check['wins']==saved['wins'] and abs(check['exact_mean_success']-saved['exact_mean_success'])<1e-7
            for old in (6,12):
                check=train.revision(P,bank['long'],old,18);saved=x[key]['revision']['long'][f'{old}-18-changed']
                assert check['wins']==saved['wins'] and abs(check['exact_success']-saved['exact_success'])<1e-7
    for seed,xx in groups.items():
        if not partial:assert len(xx)==6 and {x['config']['mode'] for x in xx}==set(train.MODES)
        assert len({x['init_hash'] for x in xx})==1
        assert len({json.dumps(x['before'],sort_keys=True) for x in xx})==1
        assert len({x['counts']['changed_observations_proposed'] for x in xx})==1
    summary={}
    for mode,xx in modes.items():
        info={'seeds':[x['seed'] for x in xx],'per_seed':{}}
        for x in xx:
            d={}
            for key in ('before','after','stress'):
                e=x[key];d[key]={'same6':e['ordinary']['same']['6']['exact_mean_success'],'longer6':e['ordinary']['longer']['6']['exact_mean_success'],
                    'deeper6':e['ordinary']['deeper']['6']['exact_mean_success'],'fresh18':e['ordinary']['long']['18']['exact_mean_success'],
                    'stale6_18':e['revision']['long']['6-18-changed']['exact_success'],'stale12_18':e['revision']['long']['12-18-changed']['exact_success'],
                    'same6_18':e['revision']['long']['6-18-same']['exact_success'],'same12_18':e['revision']['long']['12-18-same']['exact_success']}
            info['per_seed'][str(x['seed'])]=d
        for key in ('before','after','stress'):
            ds=[v[key] for v in info['per_seed'].values()];info[key]={m:float(np.mean([d[m] for d in ds])) for m in ds[0]}
        summary[mode]=info
    print('Verified',len(raws),'rows and',len(groups),'paired seeds.')
    for mode,x in summary.items():print(mode,{k:round(v,3) for k,v in x['after'].items()})
    (root/'summary.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path');p.add_argument('--partial',action='store_true');a=p.parse_args();audit(a.path,a.partial)
