"""Frozen replication-panel extension; no training or checkpoint fitting."""
from pathlib import Path
import hashlib,json,platform
import numpy as np
from probe import setup,summary,p_correct,base,HERE
from tangent import exponent
SOURCE=HERE.parent/'oscillation_replication/results'
SEEDS=[99013,99014]
def main():
    records={'source':str(SOURCE.relative_to(HERE.parent)), 'bank_seeds':SEEDS,'boards_per_bank':64,'platform':platform.platform(),'numpy':np.__version__,'policies':{}}
    for f in sorted(SOURCE.glob('*.json')):
        if f.name=='summary.json':continue
        raw=f.read_bytes();d=json.loads(raw);P={k:np.array(v,'f') for k,v in d['weights'].items()}
        rec={'sha256':hashlib.sha256(raw).hexdigest(),'mode':d['config']['mode'],'offset':d['config']['offset'],'seed':d['seed'],'banks':{}}
        for s in SEEDS:
            rng=np.random.default_rng(s);boards=[base.make_board(rng,2,4,6) for _ in range(64)]
            x,trace,margin,check=setup(boards,P);H=trace(P,x);check(P,H,x);m=margin(H);pm=p_correct(m[-64:])
            rec['banks'][str(s)]={'state_recurrence':summary(H,m,x),'strong_per_board':((pm.min(0)<.25)&(pm.max(0)>.75)).tolist(),'tangent':exponent(P,boards)}
        records['policies'][f.stem]=rec
        print(f.stem,[z['state_recurrence']['late_strong_flip_count'] for z in rec['banks'].values()],[round(z['tangent']['median'],4) for z in rec['banks'].values()],flush=True)
    assert len(records['policies'])==29
    (HERE/'replication_results.json').write_text(json.dumps(records,indent=2)+'\n')
    rows={}
    for mode in sorted(set(v['mode'] for v in records['policies'].values()))+['all_active']:
        r=[b for p in records['policies'].values() if p['offset']==1000 and (mode=='all_active' or p['mode']==mode) for b in p['banks'].values()]
        strong=np.array([i for b in r for i in b['strong_per_board']]);e=np.array([i for b in r for i in b['tangent']['per_board']]);pos=e>0
        rows[mode]={'n':len(e),'strong_flip_count':int(strong.sum()),'sign_flip_count':int(sum(b['state_recurrence']['late_signflip_board_fraction']*64 for b in r)),
                    'period1':sum(b['state_recurrence']['period_counts']['0.001'].get('1',0) for b in r),'unresolved':sum(b['state_recurrence']['period_counts']['0.001'].get('0',0) for b in r),
                    'median_tangent':float(np.median(e)),'positive_tangent':int(pos.sum()),
                    'crosstab':{'strong_and_positive':int((strong&pos).sum()),'strong_and_nonpositive':int((strong&~pos).sum()),'nonstrong_and_positive':int((~strong&pos).sum()),'nonstrong_and_nonpositive':int((~strong&~pos).sum())},
                    'correlation_strong_with_tangent':float(np.corrcoef(strong,e)[0,1]) if strong.any() and (~strong).any() else None}
        print(mode,rows[mode])
    (HERE/'replication_summary.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':main()
