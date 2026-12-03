import collections
import itertools
import json
from pathlib import Path
from verify import fit
a=json.loads(Path('motifs.json').read_text())
r=max(a,key=lambda row:len(row['core']))
donors=set(r['forced'])
results=[]
for n in range(len(donors)+1):
 for subset in itertools.combinations(sorted(donors),n):
    results.append(dict(retained=subset,sat=fit(frozenset(r['word']),donors-set(subset))))
counts=collections.Counter(len(t['retained']) for t in results if not t['sat'])
seed29=[{i for i,k in enumerate(w) if k=='1'} for w in Path('published29.txt').read_text().splitlines()[1:]]
code=set()
for w in seed29:
 for _ in range(7):
    code.add(tuple(sorted(w))); w={28 if i==28 else 7*(i//7)+(i+1)%7 for i in w}
assert len(code)==42 and all(len(w)==7 for w in code)
d=min(len(set(u)^set(v)) for u,v in itertools.combinations(code,2));assert d==10
Path('boundary.json').write_text(json.dumps(dict(word=r['word'],counts=counts,subsets=results,
      other_code=sorted(code),comparisons=861,minimum_distance=d))+'\n')
print(counts)
