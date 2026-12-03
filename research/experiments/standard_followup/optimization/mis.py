from pathlib import Path
import json,gzip
from collections import Counter
HERE=Path(__file__).resolve().parent
OLD=HERE.parents[1]/'standard_discovery_20261203/combinatorial'
def members(s):
    return [i for i in range(s.bit_length()) if s & 1<<i]
def main():
    data=json.load(gzip.open(OLD/'mis_raw.json.gz'))
    banks={}
    misses=[]
    stats={'learned':{},'mindeg':{}}
    for row in data['rows']:
        ix=row['graph']
        if ix not in banks:
            n=row['n']
            adj=[0]*n
            for u,v in row['edges']:adj[u]|=1<<v;adj[v]|=1<<u
            masks=[0]
            for i,neigh in enumerate(adj):
                masks.extend([s | 1<<i for s in masks if not s&neigh])
            bysize=[[] for _ in range(n+1)]
            for s in masks:bysize[s.bit_count()].append(s)
            assert max(map(int.bit_count,masks))==row['opt']
            banks[ix]=(bysize,adj)
        bysize,adj=banks[ix]
        for arm in stats:
            if arm=='mindeg' and row['seed']!=42:continue
            s=sum(1<<i for i in row[arm])
            gap=row['opt']-s.bit_count()
            if gap:
                # Every feasible larger exchange includes an exactly-one-larger subset
                # that retains the intersection with the incumbent.
                targets=bysize[s.bit_count()+1]
                dest=min(targets,key=lambda t:((s&~t).bit_count(),t))
                radius=(s&~dest).bit_count()
                misses.append(dict(graph=ix,draw=row['draw'],seed=row['seed'] if arm=='learned' else None,arm=arm,
                                   gap=gap,inc=s,dest=dest,remove=members(s&~dest),add=members(dest&~s),radius=radius))
            for cap in [0,1,2,3]:
                p=s
                # Equivalent to enumerating all local exact +1 exchanges and taking
                # the first under a deterministic resulting-set bitmask ordering.
                while cap:
                    hits=(t for t in bysize[p.bit_count()+1] if (p&~t).bit_count()<=cap)
                    nxt=min(hits,default=None)
                    if nxt is None:break
                    p=nxt
                stats[arm][cap]=stats[arm].get(cap,0)+int(p.bit_count()==row['opt'])
    print(stats)
    for arm in stats:
        rows=[m for m in misses if m['arm']==arm]
        unique={ (m['graph'],m['inc']):m for m in rows}
        print(arm,Counter(m['radius'] for m in rows),Counter(m['radius'] for m in unique.values()),
              sorted(rows,key=lambda m:-m['radius'])[:1])
    (HERE/'mis_exchanges.json').write_text(json.dumps(dict(stats=stats,misses=misses),separators=(',',':'))+'\n')
if __name__=='__main__':main()
