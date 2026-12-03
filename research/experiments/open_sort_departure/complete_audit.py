"""Complete direct truth-table proofs where the initial finite input set alone is insufficient."""
import json,gzip
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from collections import Counter
from audit import design
from rank_census import setup,here
from pysat.solvers import Solver
from prepare import counterexample

def decode(core,rank,model):
    cur=1;net=[]
    for l in core:
        fixed=[(a+(a>=rank),b+(b>=rank)) for a,b in l]
        free=sorted(set(range(28))-{i for e in fixed for i in e})
        extra=[]
        for i in free:
            for j in free:
                if i<j and cur in model:extra.append((i,j))
                cur+=1
        net.append(fixed+extra)
    return net

def run(args):
    rank,t,e,initial=args
    base,_=setup();base[t].remove(e)
    xs=initial.copy()
    while True:
        cnf=design(base,rank,7,None,xs)
        with Solver(name='glucose4',bootstrap_with=cnf.clauses) as s:
            if not s.solve():break
            net=decode(base,rank,set(s.get_model()))
        x=counterexample(28,net)
        assert x is not None and x not in xs
        xs.append(x)
    return dict(rank=rank,level=t,edge=e,extra=xs[len(initial):])

if __name__=='__main__':
    rows=json.loads((here/'augment.json').read_text())
    pools={r['rank']:r['seed_inputs']+[h['input'] for h in r['history']] for r in rows}
    todo=[]
    with gzip.open(here/'delete.jsonl.gz','rt') as f,gzip.open(here/'delete_audit.jsonl.gz','rt') as g:
        count=0
        for l,m in zip(f,g,strict=True):
            case=json.loads(l);rank,t,e,n,ok,conf=json.loads(m)
            assert (rank,t,e)==(case['rank'],*case['removed'])
            count+=1
            if not ok:todo.append((rank,t,e,pools[rank]+[h['input'] for h in case['history']]))
    assert count==4256
    with ProcessPoolExecutor(5,mp_context=get_context('fork')) as pool: results=list(pool.map(run,todo))
    (here/'augmented_inputs.json').write_text(json.dumps(results))
    print('completed',len(results),'of',count,'initial exceptions')
