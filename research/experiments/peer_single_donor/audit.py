import json,hashlib
from pathlib import Path
import numpy as np
import baseline as r
import run as s
p=Path(__file__).resolve().parent
data=json.loads((p/'results.json').read_text())
orig=p.parent/'peer_puzzles/results/sliding.json'
assert hashlib.sha256(orig.read_bytes()).hexdigest()==data['source_hash']
o=json.loads(orig.read_text());r.setup('sliding')
r.TRAIN=np.array(data['train']);r.TEST=np.array(data['test'])
assert o['train']==data['train'] and o['test']==data['test']
masks=[r.TEST,r.TEST[r.D[r.TEST]>r.D[r.TRAIN].max()]]
out={}
for seed in r.SEEDS:
    bank,support=s.matched(seed,o['source'])
    assert support==data['support'][str(seed)]
    own,pooled=r.match(seed,o['source'])
    rows=[x for x in data['results'] if x['seed']==seed]
    assert rows[0]['restore']==rows[1]['restore']==rows[2]['restore']
    old=[x for x in o['results'] if x['seed']==seed and x['mode']=='ordinary-extra'][0]
    vals=[old,*rows]
    result={}
    for x in vals:
        pol=r.Pol(seed);pol.w=[np.array(z,'f') for z in x['weights']]
        v=r.exact(pol);assert np.max(np.abs(v-x['values']))<1e-5
        assert x['digest']==next(y['digest'] for y in o['pre'] if y['seed']==seed)
        xpad=x['tot']['padded']+(0 if x['mode']=='ordinary-extra' else len(r.TRAIN)*r.H*r.SOURCE)
        assert xpad==old['tot']['padded']
        result[x['mode']]=[float(v[m].mean()) for m in masks]
    out[seed]=dict(donor=s.DONOR[seed],scores=result,original_support_count=sum(len(v) for a in own.values() for v in a.values()),new_support_count=sum(x['count'] for x in support),original_strata=sum(len(a) for a in own.values()),new_strata=len(support),restores=sum(x[2] for x in rows[0]['restore']))
(p/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
for seed,x in out.items():print(seed,x)
for mode in ['ordinary-extra',*s.ARMS]:print(mode,[round(100*z,2) for z in np.mean([v['scores'][mode] for v in out.values()],0)])
