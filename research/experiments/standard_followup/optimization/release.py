from collections import deque
from functools import lru_cache
from pathlib import Path
import json,gzip
from neutral import members
HERE=Path(__file__).resolve().parent
OLD=HERE.parents[1]/'standard_discovery_20261203/combinatorial'
def main():
    original=json.load(gzip.open(OLD/'mis_raw.json.gz'))['rows']
    rows=json.load(open(HERE/'mis_neutral.json'))
    cases=[]
    for row in rows:
        if row['distance']>=0:continue
        g=row['graph'];rec=next(s for s in original if s['graph']==g)
        n=rec['n'];root=row['inc'];full=(1<<n)-1;k=root.bit_count()
        adj=[0]*n
        for i,j in rec['edges']:adj[i]|=1<<j; adj[j]|=1<<i
        def moves(p,floor):
            for i in members(p):
                if p.bit_count()>floor:yield p^(1<<i)
            for j in members(full^p):
                c=adj[j]&p
                if c==0:yield p|(1<<j)
                if c.bit_count()<=1:
                    for i in members(c if c else p):yield p^(1<<i)^(1<<j)
        @lru_cache(None)
        def fill(p):
            if p.bit_count()>k:return 1.
            candidates=[i for i in members(full^p) if adj[i]&p==0]
            if not candidates:return 0.
            return sum(fill(p|1<<i) for i in candidates)/len(candidates)
        q=sum(fill(root^(1<<i)) for i in members(root))/k
        for floor in range(k,-1,-1):
            pred={root:None};queue=deque([root]);end=None
            while queue:
                p=queue.popleft()
                if p.bit_count()>k:end=p;break
                for v in moves(p,floor):
                    if v not in pred:pred[v]=p;queue.append(v)
            if end is not None:break
        trace=[]
        while end is not None:
            assert all((adj[i]&end)==0 for i in members(end))
            trace.append(end);end=pred[end]
        trace.reverse()
        cases.append(dict(graph=g,inc=root,radius=row['radius'],loss=k-floor,actions=len(trace)-1,trace=trace,
                          one_deletion_uniform_fill=q,restart=row['restart']))
    print([(r['graph'],r['loss'],r['actions'],r['one_deletion_uniform_fill']) for r in cases])
    (HERE/'mis_release.json').write_text(json.dumps(cases,separators=(',',':'))+'\n')
if __name__=='__main__':main()
