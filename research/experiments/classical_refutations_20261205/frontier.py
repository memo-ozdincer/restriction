from pathlib import Path
from time import perf_counter
from subprocess import run
import gzip,json,sys
from xor_external import random_rows


def run_solver(lines):
    r = run([sys.argv[1]],input=''.join(s+'\n' for s in lines),text=True,capture_output=True,check=True)
    return [line.split() for line in r.stdout.splitlines()]


def line(n,rows,extra):
    return f'{n} {extra} 2000000 '+' '.join(map(str,rows))


def check(witness,n,rows):
    have = {1<<i for i in range(n)}
    for s in witness:
        a,b,c = map(int,s.split(','))
        assert a in have and b in have and a^b==c
        have.add(c)
    assert set(rows)<=have


checks = []
expected = []
for n in (4,5):
    with gzip.open(f'xor{n}.tsv.gz','rt') as f:
        for idx,row in enumerate(f):
            if n==5 and idx%41: continue
            raw,d = row.rstrip('\n').split('\t')
            rows = list(map(int,raw.split()))
            extra = int(d)-len(rows)
            for k in range(max(0,extra-1),extra+1):
                checks.append(line(n,rows,k))
                expected.append((n,rows,k==extra))
for (n,rows,ok),result in zip(expected,run_solver(checks),strict=True):
    assert result[0]==('SAT' if ok else 'UNSAT')
    if ok: check(result[2:],n,rows)
print(json.dumps(dict(ground_truth_checks=len(checks))),flush=True)
for seed in (0,1):
    rows = random_rows(10,.4,seed)
    for extra in range(4,7):
        start = perf_counter()
        result = run_solver([line(10,rows,extra)])[0]
        if result[0]=='SAT': check(result[2:],10,rows)
        print(json.dumps(dict(seed=seed,rows=rows,extra=extra,status=result[0],nodes=int(result[1]),
                              seconds=perf_counter()-start,witness=result[2:])),flush=True)
        if result[0]!='UNSAT': break
