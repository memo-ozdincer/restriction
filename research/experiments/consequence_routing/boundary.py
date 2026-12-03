"""Look for a shortest ordered interaction stream where strict JIT loses."""
from collections import deque
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from run import layout_graph, exact, replay


def census(n, cap=150000):
    pos, nxt = layout_graph(n)
    pairs = list(combinations(range(n),2))
    distances = [abs(pos[:,a]-pos[:,b]) for a,b in pairs]
    improving = [dist[nxt] < dist[:,None] for dist in distances]
    initial = np.zeros(len(nxt),dtype=np.int16)
    queue = deque([(initial,())])
    seen = {initial.tobytes()}
    counts = {}
    while queue and len(seen)<=cap:
        suffix,seq = queue.popleft()
        counts[len(seq)] = counts.get(len(seq),0)+1
        for pair,dist,allowed in zip(pairs,distances,improving):
            start = np.where(dist==1,suffix,1000)
            jit = start.copy()
            for _ in range(n-2):
                jit = np.minimum(jit,np.where(allowed,jit[nxt]+1,1000).min(1))
            # A JIT solution is unrestricted optimal iff its finite costs
            # are 1-Lipschitz along every adjacent SWAP (triangle inequality).
            if (jit[:,None]>jit[nxt]+1).any():
                bad = int(np.nonzero((jit[:,None]>jit[nxt]+1).any(1))[0][0])
                layout = np.argsort(pos[bad]).tolist()
                rename = {logical:i for i,logical in enumerate(layout)}
                stream = [(rename[a],rename[b]) for a,b in (pair,*seq)]
                witness = {}
                for arm in ['free','jit']:
                    cost,path=exact(n,stream,arm)
                    assert cost == replay(n,stream,path)
                    witness[arm]=dict(cost=cost,path=path)
                assert witness['free']['cost']<witness['jit']['cost']
                return dict(n=n,sequence=stream,depth_counts=counts,seen=len(seen),**witness)
            norm = (jit-jit.min()).astype(np.int16)
            key = norm.tobytes()
            if key not in seen:
                queue.append((norm,(pair,*seq)))
                seen.add(key)
    return dict(n=n,depth_counts=counts,seen=len(seen),closed=not queue)


if __name__=='__main__':
    rows=[]
    for n in [3,4,5]:
        row=census(n)
        rows.append(row)
        if 'sequence' in row:
            break
    Path(__file__).with_name('boundary.json').write_text(json.dumps(rows,indent=2)+'\n')
    print(rows)
