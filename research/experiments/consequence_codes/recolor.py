import json,itertools,random,time,os
from pathlib import Path
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from functools import cache

base=Path(__file__).resolve().parent
source=Path(os.environ.get('PACKING_SOURCE',base.parent/'open_code_departure/published31.txt'))
ref=[int(x,16) for x in source.read_text().splitlines() if not x.startswith('$')]
def masks(n,k):
    return (sum(1<<i for i in subset) for subset in itertools.combinations(range(n),k))
@cache
def candidates(size):
    return [r for r in masks(31,size) if all((r&w).bit_count()<3 for w in ref)]
def test(group):
    start=time.monotonic()
    mask=sum(1<<i for i in group); m=len(group)
    subsets=[[sum(1<<i for i in sub) for sub in itertools.combinations(group,k)] for k in range(m+1)]
    old=[(w&~mask,subsets[(w&mask).bit_count()]) for w in ref]
    # Each domain literal selects one legal assignment for a single incumbent.
    pool=IDPool();clauses=[]; domains=[]
    for r,labs in old:
        vs=[pool.id() for _ in labs];domains.append(vs)
        clauses.append(vs)
        clauses.extend(CardEnc.atmost(vs,1,vpool=pool,encoding=EncType.seqcounter).clauses)
    for i,(r,la) in enumerate(old):
        for j,(s,lb) in enumerate(old[:i]):
            cap=2-(r&s).bit_count()
            if cap>=min(la[0].bit_count(),lb[0].bit_count()):continue
            for u,vu in zip(la,domains[i]):
                for v,vv in zip(lb,domains[j]):
                    if (u&v).bit_count()>cap:clauses.append([-vu,-vv])
    results=[]
    for h in range(1,min(m,6)+1):
        # h=0 cannot change any conflict with an incumbent.
        inside=subsets[h][0]
        add=[]
        restrictions=[]
        for r in candidates(6-h):
            if r&mask:continue
            w=r|inside
            blocked=[]
            for j,(s,labs) in enumerate(old):
                cap=2-(r&s).bit_count()
                if cap>=min(h,labs[0].bit_count()):continue
                forb=[v for v,l in zip(domains[j],labs) if (l&inside).bit_count()>cap]
                if len(forb)==len(labs):break
                blocked.extend(forb)
            else:
                var=pool.id();add.append((var,w))
                restrictions.extend([[-var,-v] for v in blocked])
        if not add:results.append(dict(h=h,res=0,candidates=0));continue
        with Solver(name='g4',bootstrap_with=clauses) as solver:
            for c in restrictions:solver.add_clause(c)
            solver.add_clause([v for v,w in add])
            solver.conf_budget(20000);ans=solver.solve_limited()
            row=dict(h=h,res=2 if ans is None else int(ans),candidates=len(add),stats=solver.accum_stats())
            if ans:
                true=set(solver.get_model())
                accepted=[r|next(l for v,l in zip(vs,labs) if v in true) for (r,labs),vs in zip(old,domains)]
                accepted.append(next(w for v,w in add if v in true))
                assert len(accepted)==len(ref)+1 and all((u^v).bit_count()>=8 for u,v in itertools.combinations(accepted,2))
                row['witness']=accepted
            results.append(row)
    return dict(group=group,rows=results,seconds=time.monotonic()-start)
def groups():
    rng=random.Random(641159)
    for m in range(2,7):
        seen=set()
        while len(seen)<12:
            g=tuple(sorted(rng.sample(range(31),m)))
            if g not in seen:seen.add(g);yield g
if __name__=='__main__':
    import multiprocessing as mp
    # Share unconditional residual cache by fork, avoiding repeated scan.
    for k in range(6):candidates(k)
    with mp.get_context('fork').Pool(3) as pool:
        for r in pool.imap(test,groups()):
            print(json.dumps(r),flush=True)
