from collections import Counter
from functools import lru_cache
from pathlib import Path
import hashlib
import json
import random
import sys
import tarfile
import time

HERE = Path(__file__).resolve().parent

def evaluate(formula, row, number):
    @lru_cache(None)
    def false(s):
        return tuple(i for i,clause in enumerate(formula) if not any(
            bool(s & (1 << (abs(v)-1))) == (v>0) for v in clause))

    path=row['witness']['1']
    assert len(false(path[-1]))==0 and all(len(false(s))==1 for s in path[:-1])
    details=[]
    for s,t in zip(path,path[1:]):
        mask=s^t
        assert mask.bit_count()==1
        var=mask.bit_length()
        unsat=false(s)
        details.append(dict(state=s,unsatisfied_clause=1+unsat[0],flip=var,
                            focused=any(abs(v)==var for v in formula[unsat[0]])))
    rng=random.Random(23932+number)
    while True:
        control=rng.randrange(1<<20)
        if control!=path[0] and len(false(control))==1:
            break
    @lru_cache(None)
    def candidates(s,idx):
        variables=[abs(v) for v in formula[idx]]
        # At one chosen clause all its variables repair it. Actual break counts
        # count formerly satisfied clauses that become false on each flip.
        old=set(false(s))
        costs=[len(set(false(s^(1<<(v-1))))-old) for v in variables]
        return variables,[v for v,c in zip(variables,costs) if c==min(costs)]

    out={}
    for name,initial in [('witness',path[0]),('control',control)]:
        for cap in (1,91):
            for mix in (0,.1):
                key=f'{name}_cap{cap}_mix{mix:g}'
                wins=0
                examples={}
                for seed in range(128):
                    rng=random.Random(83290+1000*number+seed)
                    s=initial
                    track=[]
                    for step in range(128):
                        unsat=false(s)
                        if not unsat:
                            break
                        clause=rng.choice(unsat)
                        variables,best=candidates(s,clause)
                        v=rng.choice(variables if rng.random()<.3 else best)
                        # Draw for both arms, so identical paths consume identical draws.
                        broad=rng.random()
                        free=rng.randrange(1,21)
                        if broad<mix:
                            v=free
                        nxt=s^(1<<(v-1))
                        accepted=len(false(nxt))<=cap
                        if accepted:
                            s=nxt
                        track.append(v if accepted else -v)
                    won=not false(s)
                    wins+=won
                    key2='win' if won else 'miss'
                    if key2 not in examples:
                        examples[key2]=dict(seed=seed,flips=track,final=s)
                out[key]=dict(wins=wins,attempts=128,examples=examples)
    false.cache_clear()
    candidates.cache_clear()
    return dict(instance=row['instance'],witness=path,steps=details,control=control,conditions=out)

def main():
    started=time.time()
    panels=[json.loads((HERE/f'panel_{lo}_{hi}.json').read_text()) for lo,hi in [(1,12),(13,32)]]
    rows=[]
    with tarfile.open(sys.argv[1]) as archive:
        for number,r in enumerate([r for p in panels for r in p['rows']],1):
            if '1' not in r['witness']:
                continue
            raw=archive.extractfile(r['instance']).read()
            assert hashlib.sha256(raw).hexdigest()==r['sha256']
            clauses=[tuple(map(int,l.split()[:3])) for l in raw.decode().splitlines()
                     if len(l.split())==4 and l.split()[-1]=='0']
            assert len(clauses)==91
            rows.append(evaluate(clauses,r,number))
    import gzip
    with gzip.GzipFile(HERE/'walks.json.gz','wb',mtime=0) as f:
        f.write(json.dumps(dict(seconds=time.time()-started,rows=rows)).encode())

if __name__=='__main__':
    main()
