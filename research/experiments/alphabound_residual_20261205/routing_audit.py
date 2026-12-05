"""Replay closed topology certificates with dense all-pairs Bellman operators."""
import hashlib
import itertools
import json
from collections import deque
from pathlib import Path
import numpy as np

here=Path(__file__).resolve().parent
def distances(adj):
    n=len(adj)
    d=np.full((n,n),10000,dtype=np.int32)
    np.fill_diagonal(d,0)
    for i,vs in enumerate(adj):
        for j in vs:d[i,j]=1
    for k in range(n):
        d=np.minimum(d,d[:,k,None]+d[None,k,:])
    return d

def check(row):
    n=row['n'];edges=row['edges']
    hardware=[[] for _ in range(n)]
    for u,v in edges:
        hardware[u].append(v);hardware[v].append(u)
    physical=distances(hardware)
    perms=list(itertools.permutations(range(n)))
    ids={p:i for i,p in enumerate(perms)}
    adj=[[] for _ in perms]
    for i,p in enumerate(perms):
        for u,v in edges:
            child=list(p);child[u],child[v]=child[v],child[u]
            adj[i].append(ids[tuple(child)])
    unrestricted=distances(adj)
    ops=[]
    for a,b in itertools.combinations(range(n),2):
        ds=[physical[p.index(a),p.index(b)] for p in perms]
        at=np.flatnonzero(np.array(ds)==1)
        restricted=distances([[j for j in vs if ds[j]<ds[i]] for i,vs in enumerate(adj)])
        ops.append((at,unrestricted[:,at],restricted[:,at]))
    zero=np.zeros(len(perms),dtype=np.int32)
    queue=deque([zero]);seen={zero.tobytes()}
    while queue:
        v=queue.popleft()
        for at,free,jit in ops:
            value=(free+v[at]).min(axis=1)
            assert np.array_equal(value,(jit+v[at]).min(axis=1))
            value-=value.min()
            key=value.tobytes()
            if key not in seen:
                queue.append(value);seen.add(key)
    assert len(seen)==row['states']
    return dict(n=n,graph=row['graph'],verified=len(seen),sha256=hashlib.sha256(b''.join(sorted(seen))).hexdigest())

for line in (here/'routing.jsonl').read_text().splitlines():
    row=json.loads(line)
    if row['status']=='closed':print(json.dumps(check(row)))
