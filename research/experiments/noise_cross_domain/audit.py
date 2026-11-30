import argparse,json
from pathlib import Path
import numpy as np
import run

def audit(path):
    rows=[json.loads(f.read_text()) for f in sorted(Path(path).glob('*.json')) if f.name!='summary.json']
    assert len(rows)==20
    data={(r['mode'],r['seed']):r for r in rows}; assert len(data)==20
    maxdiff=0.
    for seed in (42,43,44,45):
        group=[data[m,seed] for m in run.MODES]
        for k in ('initial_hash','fork_hash'):
            assert len({r[k] for r in group})==1
        for r in group:
            c=r['config'];s=r['counts'];n=c['updates']*c['batch']*c['groups']
            assert s['attempts']==n and s['forward_ticks']==n*18 and s['backward_ticks']==n*6
            assert 0<=s['wins']<=n
            w={k:np.array(v,'f') for k,v in r['weights'].items()}
            for width,kind,ticks in [(5,'balanced',[6]),(16,'balanced',[18,32]),(32,'balanced',[48,64]),(32,'propagate',[48,64])]:
                ev=run.ev(w,width,kind,ticks,c['eval_n'],90000+width+1000*('balanced','random','propagate').index(kind))
                for t in ticks:
                    a,b=ev[str(t)],r['eval'][f'{width}-{kind}'][str(t)]
                    assert a['sampled']==b['sampled'] and a['greedy']==b['greedy']
                    maxdiff=max(maxdiff,abs(a['exact']-b['exact']))
                    assert abs(a['exact']-b['exact'])<1e-6
    summary={}
    for m in run.MODES:
        summary[m]={}
        for split in rows[0]['eval']:
            summary[m][split]={t:dict(exact_mean=float(np.mean([data[m,s]['eval'][split][t]['exact'] for s in (42,43,44,45)])),
                                       exact_per_seed=[data[m,s]['eval'][split][t]['exact'] for s in (42,43,44,45)],
                                       sampled=sum(data[m,s]['eval'][split][t]['sampled'] for s in (42,43,44,45)))
                               for t in rows[0]['eval'][split]}
        print(m,{f'{split}/{t}':round(summary[m][split][str(t)]['exact_mean'],4) for split,t in [('5-balanced',6),('8-balanced',12),('16-balanced',24),('32-balanced',48),('32-propagate',64)]})
    print('verified 20 runs, paired forks, exact arithmetic, training budgets; max probability discrepancy',maxdiff)
    Path(path,'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path');audit(p.parse_args().path)
