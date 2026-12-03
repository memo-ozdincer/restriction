import itertools
import json
from pathlib import Path
import time
from probe import SEED, cliques, words
import numpy as np

start=time.perf_counter()
rows=[]
for k in (10,15):
 known=set(SEED)
 images={}
 for p in itertools.permutations([25,26,27]):
    def change(w):
        return (w&((1<<25)-1))|sum(((w>>(25+i))&1)<<v for i,v in enumerate(p))
    images[frozenset(map(change,SEED))]=p
 for row in map(json.loads,Path(f'radius{k}.jsonl').read_text().splitlines()):
    m=row['mask']
    assert row[str(k)]['exhaustive'] and row[str(k+1)]['exhaustive']
    if row[str(k)]['count']==1:continue
    kept={w for i,w in enumerate(SEED) if not ((m>>i)&1)}
    ws=list(map(int,words['w'][(words['m']&np.uint64(((1<<40)-1)^m))==0]))
    solutions,calls,done=cliques(ws,k)
    assert done and len(solutions)==row[str(k)]['count']
    for sol in solutions:
        code=frozenset(kept|set(sol));assert len(code)==40
        assert all((x^y).bit_count()>=10 for x,y in itertools.combinations(code,2))
        if code!=known: rows.append(dict(k=k,mask=m,delta=sorted(code-known),image=images.get(code)))
print(len(rows),sum(r['image'] is None for r in rows))
Path('neutral.json').write_text(json.dumps(rows)+'\n')
