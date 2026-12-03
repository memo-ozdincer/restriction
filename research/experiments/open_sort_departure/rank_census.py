import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from time import monotonic
here=Path(__file__).resolve().parent
prior=here.parent/'departure_sort_construct'
sys.path.insert(0,str(prior))
from inverse import restrict,row
from redundant import inert
from extend_sat import Star
from pysat.card import CardEnc
from prepare import counterexample

def setup():
    parent,_=restrict(8)
    (lev,edge),=json.loads((prior/'inverse.json').read_text())['redundant']
    small=[list(l) for l in parent]
    small[lev].remove(edge)
    return small,(lev,edge)

def test(task):
    rank,tag,level,edge,seedxs=task
    core,_=setup()
    core[level].append(edge)
    star=Star(28,core,rank)
    star.s.append_formula(CardEnc.atmost([-o[None] for o in star.choices],bound=5,vpool=star.pool).clauses)
    xs=[]
    # Fixed original failing input histories are useful across distinct edits.
    for x in seedxs:
        star.example(x)
        xs.append(x)
    for _ in range(120):
        ok,net=star.candidate(20000)
        if ok is not True: break
        x=counterexample(28,net)
        if x is None: break
        star.example(x)
        xs.append(x)
    else:
        ok=None
    star.s.delete()
    return dict(rank=rank,tag=tag,xs=xs,status='unsat' if ok is False else 'unknown' if ok is None else 'sorted',net=net if ok else None)

if __name__=='__main__':
    t=monotonic()
    data=json.loads((prior/'redundant.json').read_text())
    core,orig=setup()
    assert inert(core)==[(l,e) for l,e in data['inert_gates']]
    original={r['rank']:[t['x'] for t in r['tests']] for r in data['rows'] if r['tag']=='official' and r['cap']==5}
    jobs=[(rank,tag,l,e,original[rank]) for tag,(l,e) in enumerate(data['inert_gates']) for rank in range(3,27) if (l,e)!=orig]
    with ProcessPoolExecutor(8,mp_context=get_context('fork')) as ex, gzip.open(here/'census.jsonl.gz','wt') as f:
        for r in ex.map(test,jobs,chunksize=4): f.write(json.dumps(r)+'\n')
    print(len(jobs),monotonic()-t)
