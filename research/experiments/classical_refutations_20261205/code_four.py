"""Exhaustive neighborhoods of the most movable code in the sweep."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from codes import decode
import json


def clique(pool, need, distance):
    if not need:
        return []
    for i in range(len(pool)-need+1):
        x = pool[i]
        child = [v for v in pool[i+1:] if (v^x).bit_count()>=distance]
        tail = clique(child,need-1,distance)
        if tail is not None:
            return [x]+tail


def main():
    n,d,w = 24,8,6
    code = decode(Path('inputs/codes/a24.8.6.78').read_bytes(),n)
    by_blockers = defaultdict(list)
    for positions in combinations(range(n),w):
        x = sum(1<<i for i in positions)
        if x in code: continue
        blockers = tuple(i for i,v in enumerate(code) if (v^x).bit_count()<d)
        if len(blockers)<=4:
            by_blockers[blockers].append(x)
    for k in range(2,5):
        total = searched = 0
        for release in combinations(range(len(code)),k):
            total += 1
            pool = [x for size in range(k+1) for key in combinations(release,size)
                    for x in by_blockers.get(key,())]
            if len(pool)<=k: continue
            searched += 1
            witness = clique(pool,k+1,d)
            if witness:
                improved = [x for i,x in enumerate(code) if i not in release]+witness
                assert len(improved)==79 and all((x^y).bit_count()>=d for x,y in combinations(improved,2))
                print(json.dumps(dict(k=k,tested=total,searched=searched,code=improved)))
                return
        print(json.dumps(dict(k=k,tested=total,searched=searched,gains=0)),flush=True)


if __name__=='__main__':
    main()
