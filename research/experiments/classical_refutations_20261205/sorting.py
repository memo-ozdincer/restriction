from collections import Counter
from itertools import combinations
from pathlib import Path
import json


def compare(x,i,j):
    if x >> i & 1 and not (x >> j & 1):
        return x ^ (1<<i) ^ (1<<j)
    return x


def rank(vectors):
    basis = {}
    for x in vectors:
        while x:
            k = x.bit_length()
            if k not in basis:
                basis[k] = x
                break
            x ^= basis[k]
    return len(basis)


def bounds(states,n):
    errors = [x ^ (((1<<x.bit_count())-1) << (n-x.bit_count())) for x in states]
    largest = max(Counter(x.bit_count() for x in states).values())
    baseline = max((largest-1).bit_length(),max(x.bit_count()//2 for x in errors))
    return baseline,max(baseline,rank(errors))


if __name__=='__main__':
    network = json.loads(Path('network14.json').read_text())
    prefixes = [set(range(1<<14))]
    for i,j in network:
        prefixes.append({compare(x,i,j) for x in prefixes[-1]})
    assert len(network)==51 and len(prefixes[-1])==15
    for left in range(1,6):
        prefix = prefixes[-left-1]
        survivors = [0,0]
        effective = [0,0]
        for i,j in combinations(range(14),2):
            child = {compare(x,i,j) for x in prefix}
            for k,b in enumerate(bounds(child,14)):
                if [i,j]==network[-left]:
                    assert b<left
                if b<left:
                    survivors[k]+=1
                    effective[k]+=child!=prefix
        print(json.dumps(dict(remaining=left-1,surviving=survivors,effective=effective)))
