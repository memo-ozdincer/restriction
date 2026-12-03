import collections
import itertools
import json
from pathlib import Path
from verify import seed,fit

rows=[]
for row in json.loads(Path('singleton_sat.json').read_text())['rows']:
    x=frozenset(row['word'])
    donors=[i for i,w in enumerate(seed) if len(w&x)==3]
    core=None
    for i,j in itertools.combinations(donors,2):
        common=seed[i]&seed[j]
        if len(common)==2 and not (common&x):
            core=[i,j]
            break
    if core is None:
        core=donors.copy()
        for i in core.copy():
            trial=[k for k in core if k!=i]
            if not fit(x,set(donors)-set(trial)):core=trial
    assert not fit(x,set(donors)-set(core))
    assert all(fit(x,(set(donors)-set(core))|{i}) for i in core)
    rows.append(dict(word=sorted(x),orbit=row['orbit'],forced=donors,core=core))
hist=collections.Counter()
for r in rows:hist[len(r['core'])]+=r['orbit']
print(hist)
Path('motifs.json').write_text(json.dumps(rows)+'\n')
