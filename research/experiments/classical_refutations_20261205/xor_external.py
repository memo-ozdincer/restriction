from hashlib import sha256
from itertools import product
from pathlib import Path
from time import perf_counter
import json
import random
import sys
from xor import search, bounds


def measure(n, rows, limit):
    inputs = frozenset(1 << i for i in range(n))
    targets = frozenset(rows) - inputs - {0}
    start = perf_counter()
    nodes = 0
    for extra in range(limit+1):
        feasible, count = search(inputs,targets,extra)
        nodes += count
        if feasible:
            break
    lower = len(targets)+extra+(not feasible)
    return dict(lb=max(bounds(targets),lower),exact=feasible,extras=extra,nodes=nodes,
                seconds=perf_counter()-start,base=bounds(targets))


def random_rows(n,density,seed):
    rng = random.Random(hash((seed,n,n,round(density*1000))) & 0xffffffff)
    rows = []
    while len(rows)<n:
        v = sum(1<<i for i in range(n) if rng.random()<density)
        if v: rows.append(v)
    return rows


def run():
    for line in Path(sys.argv[1]).read_text().splitlines():
        r = json.loads(line)
        if not r['instance'].startswith('rand_') or not r['certified']:
            continue
        n = r['n']
        rows = random_rows(n,r['density'],r['seed'])
        fp = sha256(json.dumps({'n':n,'targets':sorted(rows)},sort_keys=True).encode()).hexdigest()[:16]
        assert fp==r['fingerprint']
        out = measure(n,rows,3)
        assert out['lb']<=r['optimal'] and (not out['exact'] or out['lb']==r['optimal'])
        print(json.dumps(dict(instance=r['instance'],published=r['optimal'],**out)),flush=True)
    for seed in (0,1):
        print(json.dumps(dict(instance=f'frontier10_seed{seed}',**measure(10,random_rows(10,.4,seed),3))),flush=True)
    blocks = [list(zip(*[list(map(int,s.split())) for s in block.strip().splitlines()]))
              for block in Path('laderman.txt').read_text().strip().split('#')]
    factors = [[sum((x%2)<<i for i,x in enumerate(row)) for row in block] for block in blocks]
    # Verify all elementary A_ij times B_kl products before timing the factors.
    for a,b in product(range(9),repeat=2):
        output = 0
        for u,v,w in zip(*factors):
            if u>>a & v>>b & 1: output ^= w
        assert output == ((1<<(3*(a//3)+b%3)) if a%3==b//3 else 0)
    for name,rows in zip(('U','V','Wt'),factors):
        print(json.dumps(dict(instance='laderman_'+name,**measure(9,rows,3))),flush=True)


if __name__=='__main__':
    run()
