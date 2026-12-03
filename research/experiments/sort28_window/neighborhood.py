import itertools
import json
from pathlib import Path
from collections import Counter
from split_sat import split
from probe import execute

net=json.loads(Path('network.json').read_text())
start=next(r['states'] for r in json.loads(Path('cones.json').read_text()) if r['prefix']==7)
layer=list(map(tuple, net[7]))
channels=set(range(28))
edits=[]
for removed in [None,*layer]:
    kept=[e for e in layer if e != removed]
    free=sorted(channels-{i for edge in kept for i in edge})
    for added in [None,*itertools.combinations(free,2)]:
        if added == removed and added is not None: continue
        candidate=kept+([added] if added else [])
        state=tuple(sorted({execute(x,[candidate]) for x in start}))
        edits.append((removed,added,state))
cache={}
def evaluate(state):
    states=set(state)
    rows=[[] for _ in range(29)]
    for x in states: rows[x.bit_count()].append(x)
    rank=[]
    for i in range(28):
        p,n=rows[28-i],rows[27-i]
        dep=set()
        for x in n:
            for b in range(28):
                if not x&(1<<b) and x|(1<<b) in states:
                    dep.add(b)
        rank.append((len(dep),i))
    high,channel=max(rank)
    if high>16: return dict(reason='support',channel=channel,max_support=high)
    for _,i in sorted(rank,reverse=True):
        if all(split(rows[28-i],rows[27-i],8,mode) is None for mode in ['AND','OR']):
            return dict(reason='split',channel=i,max_support=high)
    return dict(reason='survives',max_support=high)

if __name__=='__main__':
    out=[]
    for removed,added,state in edits:
        if state not in cache: cache[state]=(len(cache),evaluate(state))
        idx,res=cache[state]
        out.append(dict(removed=removed,added=added,states=len(state),id=idx,**res))
    print(len(out),len(cache),Counter(r['reason'] for _,r in cache.values()),flush=True)
    Path('neighborhood.json').write_text(json.dumps(out)+'\n')
