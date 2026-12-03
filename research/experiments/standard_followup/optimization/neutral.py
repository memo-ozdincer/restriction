from pathlib import Path
import gzip,json
from collections import deque
from functools import lru_cache
import numpy as np
HERE=Path(__file__).resolve().parent
OLD=HERE.parents[1]/'standard_discovery_20261203/combinatorial'
def members(s):
    while s:
        k=s&-s
        yield k.bit_length()-1
        s^=k
def main():
    evidence=json.load(open(HERE/'mis_exchanges.json'))['misses']
    records=json.load(gzip.open(OLD/'mis_raw.json.gz'))['rows']
    results=[]
    for graph in sorted({r['graph'] for r in evidence}):
        item=next(r for r in records if r['graph']==graph)
        n=item['n'];opt=item['opt'];full=(1<<n)-1
        adj=[0]*n
        for i,j in item['edges']:adj[i]|=1<<j;adj[j]|=1<<i
        @lru_cache(None)
        def restart(mask,needed):
            if needed==0:return 1.
            if mask==0:return 0.
            pool=list(members(mask))
            d=min((adj[i]&mask).bit_count() for i in pool)
            low=[i for i in pool if (adj[i]&mask).bit_count()==d]
            return sum(restart(mask&~(1<<i|adj[i]),needed-1) for i in low)/len(low)
        fresh=restart(full,opt)
        masks=[0]
        for i,neigh in enumerate(adj):
            masks.extend([s | 1<<i for s in masks if not s&neigh])
        sample={m['inc']:m for m in evidence if m['graph']==graph}
        for k in sorted({s.bit_count() for s in sample}):
            level=[s for s in masks if s.bit_count()==k]
            index={s:i for i,s in enumerate(level)}
            hits=np.zeros(len(level),dtype=bool);neighbors=[]
            for q,s in enumerate(level):
                moves=[]
                for j in members(full^s):
                    conflict=s&adj[j]
                    if conflict==0:
                        hits[q]=True
                        remove=s
                    elif conflict.bit_count()==1:remove=conflict
                    else:continue
                    moves.extend(index[s^(1<<v)^(1<<j)] for v in members(remove))
                neighbors.append(moves)
            distance=np.full(len(level),-1);distance[hits]=0
            queue=deque(np.flatnonzero(hits));pred={}
            while queue:
                pos=queue.popleft()
                for other in neighbors[pos]:
                    if distance[other]<0:
                        distance[other]=distance[pos]+1;pred[other]=pos;queue.append(other)
            p=hits.astype(float);probs={}
            for t in range(1,129):
                p=np.array([1. if hits[i] else p[moves].mean() if moves else 0. for i,moves in enumerate(neighbors)])
                if t in (8,32,128):probs[t]=p.copy()
            for mask,r in sample.items():
                if mask.bit_count()!=k:continue
                pos=index[mask];trace=[level[pos]];walk=pos
                while walk in pred:walk=pred[walk];trace.append(level[walk])
                results.append(dict(graph=graph,inc=mask,radius=r['radius'],distance=int(distance[pos]),size=len(level),
                                    terminal=int(hits.sum()),trace=trace,probs={t:float(v[pos]) for t,v in probs.items()},restart=fresh))
    print('residuals',len(results),'inaccessible',sum(r['distance']<0 for r in results))
    for r in results:
        if r['radius']==8:print(r)
    (HERE/'mis_neutral.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
if __name__=='__main__':main()
