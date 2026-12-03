"""Independent finite closure with explicit permutation distances and a route audit."""
from itertools import combinations, permutations
from collections import deque
import gzip
import json
from pathlib import Path
import numpy as np

here=Path(__file__).parent

def closure(n):
    layouts=list(permutations(range(n)))
    pairs=list(combinations(range(n),2))
    dist=np.array([[sum((p.index(a)<p.index(b)) != (q.index(a)<q.index(b)) for a,b in pairs)
                    for q in layouts] for p in layouts],dtype=np.int16)
    # In a shortest strict approach the pair can meet at any of the gaps
    # between its original two positions; other tokens preserve their order.
    masks=[]
    for a,b in pairs:
        valid=np.array([abs(s.index(a)-s.index(b))==1 for s in layouts])
        meet=np.zeros_like(dist,dtype=bool)
        for i,line in enumerate(layouts):
            lo,hi=sorted((line.index(a),line.index(b)))
            for k in range(lo,hi):
                end=(*line[:lo],*line[lo+1:k+1],line[lo],line[hi],*line[k+1:hi],*line[hi+1:])
                meet[i,layouts.index(end)]=True
        masks.append((valid,meet))
    first=np.zeros(len(layouts),dtype=np.int16)
    q=deque([first]);seen={first.tobytes()}
    while q:
        s=q.popleft()
        for valid,meet in masks:
            cost=dist+s[None,:]
            free=cost[:,valid].min(1)
            jit=np.where(meet,cost,1000).min(1)
            assert np.array_equal(free,jit)
            new=free-free.min()
            if new.tobytes() not in seen:
                seen.add(new.tobytes())
                q.append(new)
    return len(seen)

def audit_routes():
    inputs=json.load(gzip.open(here/'meeting.json.gz'))
    total=0
    for row in inputs:
        dest=here/('astar-'+row['name']+'.json')
        if not dest.exists():
            continue
        costs=[]
        for route in (case for path in here.glob('astar-'+row['name']+'*.json') for case in json.loads(path.read_text())):
            sites={k:k for k in range(row['width'])}
            i=swaps=0
            for action in route['path']:
                if action=='gate':
                    a,b=row['interactions'][i]
                    assert abs(sites[a]-sites[b])==1
                    i+=1
                else:
                    a,b=[next(w for w in sites if sites[w]==k) for k in (action,action+1)]
                    sites[a],sites[b]=sites[b],sites[a]
                    swaps+=1
            assert i==len(row['interactions']) and swaps==route['best']==route['lower'] and route['exact']
            costs.append(swaps)
            total+=1
        assert len(set(costs))==1
    return total

if __name__=='__main__':
    counts=[closure(n) for n in (3,4)]
    assert counts==[7,592]
    print('Verified normalized cost-vector counts:',counts,'and independently replayed paths:',audit_routes())
