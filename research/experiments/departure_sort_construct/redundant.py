import json,itertools
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pysat.solvers import Solver
from pysat.formula import IDPool
from inverse import row,restrict,here
from probe import fixed
from collections import Counter
from extend_sat import counterexample

def inert(core):
    """Enumerate all idle-wire compares that can never flip on the old inputs."""
    pool=IDPool();wires=[pool.id() for _ in range(27)];out=[]
    with Solver(name='cadical195') as s:
        for t,l in enumerate(core):
            free=set(range(27))-{i for e in l for i in e}
            for a,b in itertools.combinations(sorted(free),2):
                if not s.solve(assumptions=[wires[a],-wires[b]]):out.append((t,[a,b]))
            wires=fixed(s,pool,wires,[l])
    return out

def test(args):
    n,g,tag,rank,cap=args
    result=row((g,rank,cap))
    # Save only raw choices that generated the separating samples; all are reproducible.
    return dict(tag=tag,**result)

if __name__=='__main__':
    original,_=restrict(8);d=json.loads((here/'inverse.json').read_text())
    (level,edge),=d['redundant'];small=[l.copy() for l in original];small[level].remove(edge)
    inert_gates=inert(small);assert (level,edge) in inert_gates
    tasks=[(27,original,'official',r,5) for r in range(28)]
    tasks.extend([(27,original,'official',0,6)])
    for i,(t,e) in enumerate(inert_gates):
        larger=[l.copy() for l in small];larger[t].append(e)
        if (t,e)==(level,edge):continue
        for rank in [0,1,2,27]:tasks.append((27,larger,i,rank,5))
    with ProcessPoolExecutor(8,mp_context=get_context('fork')) as ex:
        rows=list(ex.map(test,tasks,chunksize=4))
    (here/'redundant.json').write_text(json.dumps(dict(inert_gates=inert_gates,rows=rows)))
    print(len(inert_gates),len(rows),Counter((r['cap'],r['result']) for r in rows),flush=True)
