"""Look for eight compatible full-size orbits in either parity class."""
import itertools
import json
import time
from run import WORDS, build, quotient


def find(adj, active, needed, stats):
    stats['calls'] += 1
    if needed == 0:
        return []
    while active.bit_count() >= needed:
        bit = active & -active
        active ^= bit
        i = bit.bit_length() - 1
        tail = find(adj, active & adj[i], needed-1, stats)
        if tail is not None:
            return [i, *tail]
    return None


start = time.monotonic()
orbits = quotient([((x << 2) & 1023) | (x >> 8) for x in WORDS])
stats = dict(calls=0)
for parity in range(2):
    groups = [g for g in orbits if len(g) == 5 and g[0].bit_count() % 2 == parity]
    answer = find(build(groups), (1 << len(groups))-1, 8, stats)
    if answer is not None:
        break
words = [] if answer is None else sorted(x for i in answer for x in groups[i])
distance = min((sum(a != b for a,b in zip(format(x,'010b'),format(y,'010b')))
                for x,y in itertools.combinations(words,2)), default=None)
assert not words or (len(set(words)) == 40 and distance >= 4)
print(json.dumps(dict(words=words, distance=distance, seconds=time.monotonic()-start,
                      parity=parity, candidate_orbits=len(groups), **stats), indent=2))
