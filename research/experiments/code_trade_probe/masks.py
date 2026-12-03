import concurrent.futures
import json
import math
import subprocess
from collections import Counter
from pathlib import Path

raw=json.loads(Path('raw.json').read_text())
subprocess.run(['c++','-O3','-std=c++17','masks.cpp','-o','masks'],check=True)
def invoke(pair):
    i,s=pair
    subprocess.run(['./masks',str(s),f'input-{i}',f'masks-{i}-{s}'],check=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=40) as pool:
    list(pool.map(invoke,[(i,s) for i in range(4) for s in range(10)]))
rows=[]
for i in range(4):
    path=raw['trials'][i]['direct']['words']
    masks=[0]*2048
    hits=[0]*1024
    for s in range(10):
        counts,possible=[list(map(int,l.split())) for l in Path(f'masks-{i}-{s}').read_text().splitlines()]
        for x,c in enumerate(counts): masks[x]+=c
        for x,c in enumerate(possible): hits[x]+=c
    assert sum(masks)==1024*math.factorial(10)
    # Superset zeta transform gives number of isometries that contain a subset.
    covers=masks.copy()
    for b in range(11):
        for subset in range(2048):
            if not subset & (1<<b): covers[subset]+=covers[subset|(1<<b)]
    assert covers[1023]==960 and covers[2047]==0
    impossible=[s for s in range(1,2048) if covers[s]==0 and all(covers[s^(1<<b)] for b in range(11) if s & (1<<b))]
    assert impossible
    legal=[x for x in range(1024) if all((x^y).bit_count()>=4 for y in path[:10])]
    degrees={x:sum((x^y).bit_count()>=4 for y in legal) for x in legal}
    top=max(degrees.values())
    eligible=[x for x in legal if degrees[x]==top]
    assert path[10] in eligible
    choices=[dict(word=x,degree=degrees[x],isometries=hits[x]) for x in legal]
    rows.append(dict(seed=i,path=path[:11],max_degree=top,legal_next=choices,
                     minimal_obstructions=[[b+1 for b in range(11) if s&(1<<b)] for s in impossible],
                     prefix_isometries=covers[1023],hist_by_obstruction_size=dict(Counter(s.bit_count() for s in impossible))))
Path('branch_results.json').write_text(json.dumps(rows,indent=2)+'\n')
