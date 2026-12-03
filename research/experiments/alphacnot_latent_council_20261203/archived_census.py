import json
from pathlib import Path
import collections
root=Path(__file__).resolve().parents[1]/'ut_published_composition/results'
modes=['frozen','fixed','noise10','noise30']
ev={m:json.load(open(root/f'{m}.json'))['eval'] for m in modes}
base=ev['frozen']
for m in modes:
    assert ev[m]['target']==base['target'] and ev[m]['hops']==base['hops']
    assert len(ev[m]['predictions'])==len(base['target'])==810
    assert all(len(p)==32 for p in ev[m]['predictions'])
def ticks(m,i):
    return [t+1 for t,a in enumerate(ev[m]['predictions'][i]) if a==base['target'][i]]
bands=[(2,11),(12,12),(13,19),(20,24),(25,40)]
out={}
for lo,hi in bands:
    idx=[i for i,h in enumerate(base['hops']) if lo<=h<=hi]
    d={}
    for m in modes:
        tt=[ticks(m,i) for i in idx]; bt=[ticks('frozen',i) for i in idx]
        lost=[i for i,t,b in zip(idx,tt,bt) if b and not t]
        gained=[i for i,t,b in zip(idx,tt,bt) if t and not b]
        d[m]={'n':len(idx),'ever_correct':sum(bool(t) for t in tt),'at32':sum(32 in t for t in tt),'transient':sum(bool(t) and 32 not in t for t in tt),'lost_ever_vs_frozen':len(lost),'gained_ever_vs_frozen':len(gained),'lost_examples':[{'row':i,'hops':base['hops'][i],'target':base['target'][i],'frozen_correct_ticks':ticks('frozen',i),'other_predictions':ev[m]['predictions'][i]} for i in lost[:5]]}
    out[f'{lo}-{hi}']=d
print(json.dumps(out,indent=2))
