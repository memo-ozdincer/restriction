"""Strict distance-decreasing swaps on small connected hardware graphs."""
import itertools
import json
import time
from collections import deque
import numpy as np


def replay_cost(edges, pairs, stream, initial, restricted):
    # Independent 0-1 BFS on literal (layout, gate index) states.
    queue = deque([(0, initial, 0)])
    seen = set()
    while queue:
        cost, layout, index = queue.popleft()
        if (layout, index) in seen:
            continue
        seen.add((layout, index))
        if index == len(stream):
            return cost
        a, b = pairs[stream[index]]
        pos = layout.index(a), layout.index(b)
        if tuple(sorted(pos)) in edges:
            queue.appendleft((cost, layout, index + 1))
        def distance(i, j):
            bfs = deque([(i, 0)])
            visited = {i}
            while bfs:
                u, depth = bfs.popleft()
                if u == j:
                    return depth
                for x, y in edges:
                    v = y if x == u else x if y == u else None
                    if v is not None and v not in visited:
                        visited.add(v)
                        bfs.append((v, depth + 1))
        for i, j in edges:
            child = list(layout)
            child[i], child[j] = child[j], child[i]
            if not restricted or distance(child.index(a), child.index(b)) < distance(*pos):
                queue.append((cost + 1, tuple(child), index))


def test(n, edges, cap=4000):
    layouts = list(itertools.permutations(range(n)))
    ids = {v: i for i, v in enumerate(layouts)}
    pairs = list(itertools.combinations(range(n), 2))
    ds = np.full((n,n), n)
    np.fill_diagonal(ds, 0)
    neighbors = []
    for a,b in edges:
        ds[a,b] = ds[b,a] = 1
        perm = list(range(n))
        perm[a],perm[b] = b,a
        neighbors.append([ids[tuple(v[i] for i in perm)] for v in layouts])
    for k in range(n):
        ds = np.minimum(ds, ds[:,k,None]+ds[None,k,:])
    nxt = np.array(neighbors).T
    pos = np.argsort(layouts)
    gates = []
    for a,b in pairs:
        d = ds[pos[:,a], pos[:,b]]
        gates.append((d, d[nxt] < d[:,None]))
    zero = np.zeros(len(layouts), dtype=np.int16)
    queue = deque([(zero, ())])
    seen = {zero.tobytes()}
    transitions = 0
    while queue:
        suffix, tail = queue.popleft()
        for gate,(d,allowed) in enumerate(gates):
            transitions += 1
            jit = np.where(d==1, suffix, 12000)
            for _ in range(int(d.max())-1):
                jit = np.minimum(jit, np.where(allowed, jit[nxt]+1,12000).min(1))
            bad = np.flatnonzero((jit[:,None] > jit[nxt]+1).any(1))
            if len(bad):
                initial = layouts[int(bad[0])]
                stream = (gate, *tail)
                free, restricted = [replay_cost(edges,pairs,stream,initial,r) for r in (False,True)]
                assert free < restricted
                return dict(status='fails', initial=initial, stream=[pairs[g] for g in stream],
                            free=free, restricted=restricted, states=len(seen), transitions=transitions)
            normalized = (jit-jit.min()).astype(np.int16)
            key = normalized.tobytes()
            if key not in seen:
                if len(seen)==cap:
                    return dict(status='capped',states=cap,transitions=transitions)
                seen.add(key)
                queue.append((normalized,(gate,*tail)))
    return dict(status='closed', states=len(seen),transitions=transitions)


if __name__ == '__main__':
    for n in (1,2,3,4,5):
        path = [(i,i+1) for i in range(n-1)]
        complete = list(itertools.combinations(range(n),2))
        graphs = {'complete':complete}
        if n>=3: graphs['path']=path
        if n>=4: graphs.update(cycle=path+[(0,n-1)],star=[(0,i) for i in range(1,n)])
        if n==4: graphs.update(paw=[(0,1),(0,2),(1,2),(2,3)], diamond=complete[:-1])
        for name, edges in graphs.items():
            start=time.monotonic()
            result=test(n,edges)
            print(json.dumps(dict(n=n,graph=name,edges=edges,seconds=time.monotonic()-start,**result)),flush=True)
