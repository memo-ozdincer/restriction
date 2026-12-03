"""Batch independent counterexample-only replay over all archived one-deletion cases."""
import gzip,json
from pathlib import Path
from multiprocessing import get_context
from concurrent.futures import ProcessPoolExecutor
from pysat.solvers import Solver
from audit import design
from rank_census import setup,here
from collections import Counter

def replay(args):
    rank,removed,xs=args
    base,_=setup()
    t,e=removed;base[t].remove(e)
    cnf=design(base,rank,7,None,xs)
    with Solver(name='glucose4',bootstrap_with=cnf.clauses) as s:
        status=s.solve();stats=s.accum_stats()
    return [rank,t,e,len(xs),not status,stats['conflicts']]

if __name__=='__main__':
    initial=json.loads((here/'augment.json').read_text())
    samples={r['rank']:r['seed_inputs']+[h['input'] for h in r['history']] for r in initial}
    with gzip.open(here/'delete.jsonl.gz','rt') as f:rows=list(map(json.loads,f))
    jobs=[(r['rank'],r['removed'], samples[r['rank']]+[h['input'] for h in r['history']]) for r in rows]
    with ProcessPoolExecutor(5,mp_context=get_context('fork')) as ex,gzip.open(here/'delete_audit.jsonl.gz','wt') as f:
        counts=Counter()
        for n,r in enumerate(ex.map(replay,jobs,chunksize=3),1):
            f.write(json.dumps(r)+'\n');counts[r[-2]]+=1
            if n%500==0: print(n,counts,flush=True)
    print(counts)
