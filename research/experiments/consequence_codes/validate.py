import gzip,json,random,itertools
from pathlib import Path
from statistics import median
import recolor
base=Path(__file__).resolve().parent
rows=json.load(gzip.open(base/'results.json.gz'))
good=[]
for r in rows:
    n,k,t,seed,mode,_=r['args']
    if k!=3 or mode!=1:continue
    rng=random.Random(seed)
    c=set(r['start'])
    for step in range(1000001):
        covered={tuple(p):w for w in c for p in itertools.combinations([i for i in range(n) if w>>i&1],2)}
        if len(covered)==n*(n-1)//2:break
        live={x:[y for y in range(n) if x!=y and tuple(sorted((x,y))) not in covered] for x in range(n)}
        x=rng.choice([x for x in live if len(live[x])>=2]);y,z=rng.sample(live[x],2)
        old=covered.get(tuple(sorted((y,z))))
        if old is not None:c.remove(old)
        c.add((1<<x)|(1<<y)|(1<<z))
    assert all((a^b).bit_count()>=4 for a,b in itertools.combinations(c,2))
    assert len(covered)==3*len(c)
    good.append(dict(n=n,seed=seed,steps=step,end=sorted(c)))
sizes={}
for n in (13,15,19):
    group=[s for s in good if s['n']==n];sizes[n]=dict(count=len(group),median_steps=median(s['steps'] for s in group),maximum_steps=max(s['steps'] for s in group))
# Planted positive controls: restore a deleted word with a partially recolored coordinate group.
w=recolor.ref.pop()
for size in range(6):recolor.candidates.cache_clear()
positive=[]
for k in (2,3,4,5,6):
    group=[i for i in range(31) if w>>i&1][:1]+[i for i in range(31) if not w>>i&1][:k-1]
    out=recolor.test(tuple(group))
    found=[s for s in out['rows'] if s['res']==1]
    assert found
    positive.append(dict(k=k,witness=found[0]['witness']))
(base/'validation.json').write_text(json.dumps(dict(stinson=good,summary=sizes,planted=positive)))
print(sizes)
