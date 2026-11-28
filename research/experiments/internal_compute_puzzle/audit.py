#!/usr/bin/env python3
"""Reconstruct final policies and verify counts, shared forks, native evaluation."""
import argparse,json
from pathlib import Path
import numpy as np
import run


def audit(directory,full=True):
    rows=[json.loads(p.read_text()) for p in sorted(Path(directory).glob('*.json')) if p.name!='summary.json']
    if full:assert len(rows)==44, len(rows)
    table={};forks={};seen=set()
    for x in rows:
        c=x['config'];tag=c['mode']+('-switch' if c['switch_back'] is not None else '')
        key=(tag,c['seed']);assert key not in seen;seen.add(key)
        hc=x['training_counts'];n=c['updates']*c['batch']*c['groups'];assert hc['attempts']==n
        assert hc['active_ticks']==12*n and hc['padded_ticks']==20*n
        assert sum(p['wins'] for p in x['phase_counts'].values())==hc['wins']
        assert all(0<=p['wins']<=p['attempts'] for p in x['phase_counts'].values())
        forks.setdefault(c['seed'],set()).add(x['fork_hash'])
        if full:assert c['prefix']==100 and c['updates']==600 and c['batch']==24 and c['groups']==4
        P={k:np.array(v,dtype='f') for k,v in x['weights'].items()};n=c['eval_n']
        banks={'same':run.bank(90001,n,2,1,2),'longer':run.bank(90002,n,2,2,3),'long':run.bank(90003,n,2,4,6),
               'deeper':run.bank(90004,n,3,1,2),'imbalanced':run.bank(90005,n,2,2,6,True)}
        for k,b in banks.items():
            replay=run.evaluate(P,b,6);orig=x['eval'][k]['6']
            assert replay['wins']==orig['wins'] and replay['total']==orig['total'],(key,k,replay,orig)
            assert abs(replay['exact_mean_success']-orig['exact_mean_success'])<1e-7
        table.setdefault(tag,[]).append(x)
    assert all(len(h)==1 and None not in h for h in forks.values()),forks
    summary={}
    for tag,xx in sorted(table.items()):
        summary[tag]={'seeds':[x['config']['seed'] for x in xx], 'eval':{k:{ticks:{'mean_exact':float(np.mean([x['eval'][k][ticks]['exact_mean_success'] for x in xx])),
                 'wins':sum(x['eval'][k][ticks]['wins'] for x in xx),'total':sum(x['eval'][k][ticks]['total'] for x in xx)} for ticks in ('3','6','9','12','18')} for k in ('same','longer','long','deeper','imbalanced')},
                 'training_wins':sum(x['training_counts']['wins'] for x in xx),'elapsed_seconds':[x['elapsed_seconds'] for x in xx]}
    print('verified',len(rows),'runs; common fork',len(forks),'seeds')
    for tag,d in summary.items(): print(tag,{k:[round(d['eval'][k][t]['mean_exact'],3) for t in ('6','12','18')] for k in ('same','longer','long','deeper')})
    Path(directory,'summary.json').write_text(json.dumps(summary,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--partial',action='store_true');a=p.parse_args();audit(a.directory,not a.partial)
