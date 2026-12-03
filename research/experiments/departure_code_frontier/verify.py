"""Independent finite verification, using named coordinate subsets and SAT clauses."""
import collections
import hashlib
import itertools
import json
import math
from pathlib import Path
import time

from pysat.solvers import Solver

seed=[frozenset(i for i,c in enumerate(row) if c=='1') for row in Path('seed.txt').read_text().split()]
assert len(seed)==40 and all(len(w)==7 for w in seed)
assert all(len(a&b)<=2 for a,b in itertools.combinations(seed,2))
grid=[{i:(5*((i//5+a)%5)+(i%5+b)%5 if i<25 else i) for i in range(28)}
      for a,b in itertools.product(range(5),repeat=2)]
assert all({frozenset(g[i] for i in w) for w in seed}==set(seed) for g in grid)

def fit(x, ignore=()):
    forced=[(i,sorted(x&w)) for i,w in enumerate(seed) if i not in ignore and len(x&w)>2]
    if any(len(shared)>3 for _,shared in forced):
        return False
    start=0; nodes=[]
    with Solver(name='cadical195') as s:
        for i,choices in forced:
            var={a:start+1+j for j,a in enumerate(choices)}
            nodes.append((i,var)); s.add_clause(list(var.values()));start+=len(var)
        for (i,first),(j,second) in itertools.combinations(nodes,2):
            for a,u in first.items():
                for b,v in second.items():
                    if len((seed[i]-{a})&(seed[j]-{b}))>=2:
                        s.add_clause([-u,-v])
        return s.solve()

if __name__=='__main__':
    start=time.perf_counter()
    grouped=collections.Counter()
    all_possible=set()
    from_new=0
    for t in itertools.combinations(range(28),6):
        x=frozenset(t)
        if all(len(x&w)<=2 for w in seed):
            from_new+=1
    for t in itertools.combinations(range(28),7):
        x=frozenset(t)
        if all(len(x&w)<=3 for w in seed): all_possible.add(x)
    mirror=set(all_possible)
    table=[]
    for x in sorted(all_possible,key=lambda z:sum(1<<i for i in z)):
        if x not in mirror: continue
        orbit={frozenset(g[i] for i in x) for g in grid}
        assert orbit<=mirror
        mirror-=orbit
        blockers=[i for i,w in enumerate(seed) if len(x&w)==3]
        outcome=fit(x)
        # Independent positive constraint control with precisely one forced mover.
        assert fit(x,blockers[1:])
        grouped[(len(orbit),outcome)]+=1
        table.append(dict(word=sorted(x),orbit=len(orbit),conflicts=len(blockers),sat=outcome))
    result=dict(possible=len(all_possible),initial_new_coordinate_candidates=from_new,
                representatives=len(table),satisfiable=sum(t['orbit']*t['sat'] for t in table),
                seconds=time.perf_counter()-start,rows=table)
    Path('singleton_sat.json').write_text(json.dumps(result)+'\n')
    print({k:v for k,v in result.items() if k!='rows'},flush=True)
