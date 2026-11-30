"""Reload native push policies, verify all saved scores, matched panel provenance."""
import json,hashlib
from pathlib import Path
import numpy as np
import run
ROOT=Path(__file__).resolve().parent
SRC=ROOT.parent/'noise_sokoban_retry/results'
out={};panels=0;discrepancies=[];hashes=set();configs=set()
for mode in ('fixed','noise','logit'):
 for seed in range(42,46):
    f=SRC/f'{mode}-{seed}.json';d=json.loads(f.read_text());config=d['config']
    assert config['mode']==mode and config['seed']==seed
    key=json.dumps({k:v for k,v in config.items() if k not in ('mode','seed','out')},sort_keys=True);configs.add(key)
    b,e=run.banks(config['eval'])
    tr=hashlib.sha256(repr(list(map(run.key,b))).encode()).hexdigest()
    ev={k:hashlib.sha256(repr(list(map(run.key,v))).encode()).hexdigest() for k,v in e.items()}
    assert tr==d['train_sha256'] and ev==d['eval_sha256'];hashes.add((tr,json.dumps(ev,sort_keys=True)))
    assert d['attempts']==config['updates']*config['batch']*config['groups']
    assert d['padded_ticks']==d['attempts']*run.H*6
    P={k:np.array(v,'f') for k,v in d['weights'].items()}
    for name,bank in e.items():
        for t in (6,12,18,32):
            rr=run.rollout(P,bank,4,t,'fixed',np.random.default_rng(901),np.random.default_rng(902),False)
            actual=[int(rr.sum()),len(rr)];expected=d['results'][name][str(t)]
            panels+=1
            if actual!=expected:discrepancies.append((f.name,name,t,actual,expected))
    out[f.stem]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'training_wins':d['history'][-1][1],'attempts':d['attempts'],'padded_ticks':d['padded_ticks'],'seconds':d['seconds'],'eval':d['results']}
    print(f.stem,'checked',panels,flush=True)
assert len(configs)==len(hashes)==1
summary={}
for mode in ('fixed','noise','logit'):
 rows=[out[f'{mode}-{seed}'] for seed in range(42,46)]
 summary[mode]={'train_wins':sum(r['training_wins'] for r in rows),'train_attempts':sum(r['attempts'] for r in rows),'ticks':sum(r['padded_ticks'] for r in rows),'seconds':sum(r['seconds'] for r in rows),
 'eval':{name:{t:[sum(r['eval'][name][t][i] for r in rows) for i in (0,1)] for t in ('6','12','18','32')} for name in ('same1','same2','long1','long2')}}
result={'panels':panels,'discrepancies':discrepancies,'paired_configs':len(configs)==1,'paired_task_hashes':len(hashes)==1,'records':out,'summary':summary}
(ROOT/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print('verified',panels,'discrepancies',discrepancies)
assert not discrepancies
