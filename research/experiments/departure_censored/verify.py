import gzip
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
from test import load,selected

reports=[]
for step in [7,11]:
    with gzip.open(f'panel{step}.txt.gz','rt') as f:
        rows=[list(map(int,line.split())) for line in f]
    sizes={move:s for move,*s in rows}
    assert all(len(v)==256 for v in sizes.values())
    if step==7:
        truth={r['move']:Fraction(r['p']) for r in load('blind_exact.json')['rows']}
    else:
        truth={m:Fraction(0) for m in sizes}
        truth.update({r['move']:Fraction(r['p']) for r in load('probabilities_11.json')})
    assert set(sizes)==set(truth)
    hist=Counter(t for v in sizes.values() for t in v)
    verified=set()
    for line in Path(f'examples{step}.txt').read_text().splitlines():
        seed,*words=map(int,line.split())
        assert len(words)==sizes[words[step-1]][seed]
        assert all((w^v).bit_count()>=4 for i,w in enumerate(words) for v in words[:i])
        verified.add(len(words))
    assert verified==set(hist)
    panel=[]
    for cap in range(31,41):
        scores={m:sum(y>=cap for y in v) for m,v in sizes.items()}
        panel.append(dict(cap=cap,**selected(scores,truth,len(sizes)//10)))
    print(step,hist,[(r['cap'],r['percent']) for r in panel])
    reports.append(dict(step=step,hist=hist,batch=len(truth)//10,rows=panel,
                        blind=str(sum(truth.values())/len(truth))))
Path('fresh.json').write_text(json.dumps(reports)+'\n')
