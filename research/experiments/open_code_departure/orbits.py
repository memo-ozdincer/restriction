from itertools import combinations
import sys
from pathlib import Path
from collections import Counter
order=int(sys.argv[1]); delta=6//order
def apply(x):
    return (x & (1<<30)) | ((x & ((1<<30)-1)) << (5*delta) & ((1<<30)-1)) | ((x & ((1<<30)-1)) >> (30-5*delta))
words=set()
for g,h in combinations(range(6),2):
    for bits in combinations([*range(5*g,5*g+5),*range(5*h,5*h+5),30],6):
        words.add(sum(1<<i for i in bits))
groups=[]
seen=set()
for x in sorted(words):
    if x in seen:continue
    orbit=[];y=x
    while y not in seen:
        seen.add(y);orbit.append(y);y=apply(y)
    if all((a & b).bit_count()<=2 for a,b in combinations(orbit,2)): groups.append(orbit)
print(len(words),len(groups),Counter(map(len,groups)))
# Every candidate orbit has one representative; invariance suffices for conflicts.
def compatible(a,b):return all((a[0]&v).bit_count()<=2 for v in b)
db=Path(f'orbits{order}.txt')
with db.open('w') as f:
    print(len(groups),file=f)
    for i,g in enumerate(groups):print(len(g),*g,file=f)
    for i,g in enumerate(groups):
        edges=[j for j in range(i) if compatible(g,groups[j])]
        print(len(edges),*edges,file=f)
