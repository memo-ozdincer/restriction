"""Explicit external execution schedule; diagnostic only."""
import json
from pathlib import Path
import numpy as np
from audit import tasks, oracle, trace, check_hash

def run(weights,R):
    out={}
    for w in (16,32):
        x,y=tasks(np.random.default_rng(57600+w),96,w)
        assert check_hash(x,y)==R['lengths'][str(w)]['sample_hash']
        z={'native_direct':R['lengths'][str(w)]['ticks'][str(4*w)],'chunks':{}}
        for k in (1,2,4):
            s=x[:,0].copy();ss=s.copy();all_ok=np.ones(len(s),bool)
            for j in range(1,w+1,k):
                xx=np.column_stack([s,x[:,j:j+k]])
                s=trace(weights,xx,6)[-1].argmax(-1)
                ss=oracle(np.column_stack([ss,x[:,j:j+k]]))
                all_ok &= s==ss
            assert np.array_equal(ss,y)
            z['chunks'][str(k)]={'n':len(y),'greedy':int((s==y).sum()),'all_chunks_correct':int(all_ok.sum()),'node_ticks_per_word':(w//k)*6*(k+1),'attention_pair_ticks_per_word':(w//k)*6*(k+1)**2}
        out[str(w)]=z
    return out
rows=[]
for f in sorted(Path('results').glob('*.json')):
    R=json.loads(f.read_text())
    if not R['qualification']['qualified']:continue
    v={'file':f.name,'frozen':run(R['prefix_weights'],R['frozen'])}
    for mode,z in R['arms'].items():v[mode]=run(z['weights'],z['eval'])
    rows.append(v)
Path('diagnostic.json').write_text(json.dumps(rows,indent=2)+'\n')
for mode in ('frozen','fixed','noise','horizon','both'):
    print(mode,{w:{'direct':sum(r[mode][w]['native_direct']['greedy'] for r in rows),'chunks':{k:sum(r[mode][w]['chunks'][k]['greedy'] for r in rows) for k in ('1','2','4')}} for w in ('16','32')})
