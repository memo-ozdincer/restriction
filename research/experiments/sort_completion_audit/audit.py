"""Independent output-set and suffix audit. Wire zero is the least significant bit."""
import argparse
import functools
import gzip
import itertools
import json
from pathlib import Path
import time


def network_output(n, x, layers):
    row = [(x >> i) & 1 for i in range(n)]
    for layer in layers:
        for i, j in layer:
            row[i], row[j] = min(row[i], row[j]), max(row[i], row[j])
    return sum(v << i for i, v in enumerate(row))


def layers(wires):
    if not wires:
        yield ()
        return
    a, *rest = wires
    yield from layers(rest)
    for idx, b in enumerate(rest):
        for tail in layers(rest[:idx] + rest[idx+1:]):
            yield ((a, b),) + tail


class Oracle:
    def __init__(self, n):
        self.n = n
        self.layers = list(layers(list(range(n))))
        self.target = {((1 << k)-1) << (n-k) for k in range(n+1)}
        first = [[network_output(n, x, [layer]) for layer in self.layers] for x in range(1 << n)]
        # Pad each block so conversion to bytes can assemble all first-layer choices in one join.
        block = (len(self.layers)+7)//8
        self.stride = block*8
        last = [sum((1 << j) for j,y in enumerate(row) if y in self.target).to_bytes(block,'little') for row in first]
        self.mask = [int.from_bytes(b''.join(last[y] for y in row),'little') for row in first]
        self.every = self.mask[0]

    def candidates(self, words):
        candidates = self.every
        for word in words:
            candidates &= self.mask[word]
            if not candidates:
                break
        return candidates

    def witness(self, mask):
        a,b = divmod((mask & -mask).bit_length()-1, self.stride)
        return [self.layers[a],self.layers[b]]

    @functools.lru_cache(maxsize=200_000)
    def fails(self, words):
        return self.candidates(words) == 0

    def core(self, words):
        ordered = sorted((x for x in words if x not in self.target),key=lambda x:(self.mask[x].bit_count(),x))
        for size in (1,2,3):
            for subset in itertools.combinations(ordered,size):
                if self.fails(tuple(sorted(subset))):
                    return sorted(subset), True
        core = set(ordered)
        for x in reversed(ordered):
            if self.candidates(sorted(core-{x})) == 0:
                core.remove(x)
        return sorted(core), len(core)==4


def run(panel, n):
    start = time.perf_counter()
    oracle = Oracle(n)
    setup = time.perf_counter()-start
    audited = {}
    cores = {}
    rows = 0
    sampled = 0
    for line in gzip.open(panel,'rt'):
        row = json.loads(line)
        rows += 1
        words = tuple(row['outputs'])
        if words not in audited:
            expected = sorted({network_output(n,x,row['prefix']) for x in range(1 << n)})
            assert expected == sorted(words)
            hits = oracle.candidates(words)
            count = hits.bit_count()
            audited[words] = count
            if count == 0 and (n == 6 or sampled < 32):
                sampled += 1
                core, exact = oracle.core(words)
                cores[row['id']] = dict(words=core, minimum=exact, residuals=len(words),
                         one_removed=[oracle.witness(oracle.candidates(set(core)-{x})) for x in core])
        assert audited[words] == row['suffix_count'], (row['id'],audited[words],row['suffix_count'])
    return dict(wires=n,rows=rows, distinct=len(audited), feasible=sum(v>0 for v in audited.values()),
                cores=cores, setup_seconds=setup,total_seconds=time.perf_counter()-start)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('n',type=int)
    a = p.parse_args()
    folder=Path(__file__).resolve().parent
    result=run(folder.parent/'sort_completion_probe'/f'panel{a.n}.jsonl.gz',a.n)
    (folder/f'audit{a.n}.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
