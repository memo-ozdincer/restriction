"""Exact unrestricted XOR synthesis with a budget on non-output gates."""
from itertools import combinations, permutations
from functools import cache
from time import perf_counter
import json
import gzip


def search(inputs, targets, extras, saturate=True):
    """Every successful path has |targets| plus at most extras gates."""
    nodes = 0
    @cache
    def visit(state, left):
        nonlocal nodes
        nodes += 1
        while True:
            missing = targets - state
            if not missing:
                return True
            options = {x ^ y for x, y in combinations(state, 2)} - state
            ready = missing & options
            if not saturate or not ready:
                break
            state |= ready
        if not saturate and any(visit(state | {z}, left) for z in sorted(ready)):
            return True
        return left > 0 and any(visit(state | {z}, left-1)
                                for z in sorted(options - targets))
    answer = visit(inputs, extras)
    visit.cache_clear()
    return answer, nodes


def bounds(targets):
    components = []
    for t in targets:
        joined = t
        for c in components.copy():
            if t & c:
                joined |= c
                components.remove(c)
        components.append(joined)
    return max(len(targets), sum(v.bit_count()-1 for v in components))


def census(n):
    inputs = frozenset(1 << i for i in range(n))
    values = sorted(set(range(1, 1 << n)) - inputs)
    maps = [[sum(1 << p[i] for i in range(n) if v >> i & 1)
             for v in range(1 << n)] for p in permutations(range(n))]
    table = {}
    count = improved = cheap = 0
    times = [0., 0.]
    visits = [0, 0]
    for size in range(n + 1):
        for target in combinations(values, size):
            if target in table:
                continue
            targets = frozenset(target)
            extra = 0
            while not search(inputs, targets, extra)[0]:
                extra += 1
            optimum = size + extra
            if extra > 0:
                for mode in range(2):
                    start = perf_counter()
                    possible, nodes = search(inputs, targets, extra-1, bool(mode))
                    times[mode] += perf_counter()-start
                    visits[mode] += nodes
                    assert not possible
            orbit = {tuple(sorted(m[v] for v in target)) for m in maps}
            base = bounds(targets)
            improved += len(orbit)*(optimum > base)
            cheap += len(orbit)*(size + min(extra, 2) > base)
            for t in orbit:
                table[t] = optimum
            count += 1
    # Independent forward enumeration of every reachable available-signal set.
    if n == 4:
        layer = {inputs}
        truth = {}
        for depth in range(max(table.values())+1):
            for state in layer:
                for k in range(min(n, depth)+1):
                    for t in combinations(sorted(state-inputs), k):
                        truth.setdefault(t, depth)
            layer = {state | {x ^ y} for state in layer for x,y in combinations(state,2)
                     if x ^ y not in state}
        assert table == truth
    with gzip.GzipFile(f'xor{n}.tsv.gz','wb',mtime=0) as out:
        for t,d in sorted(table.items()):
            out.write((' '.join(map(str,t))+'\t'+str(d)+'\n').encode())
    print(json.dumps(dict(n=n, sets=len(table), orbits=count, improved=improved,
                          first_two_budgets=cheap, maximum=max(table.values()),
                          decisive_nodes=visits, decisive_seconds=times)), flush=True)


if __name__ == '__main__':
    census(4)
    census(5)
