import json
import time
from pathlib import Path
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver

def gate(s,pool,op,a,b):
    v=pool.id()
    if op=='OR': v,a,b=-v,-a,-b
    for clause in [[-v,a],[-v,b],[v,-a,-b]]: s.add_clause(clause)
    return abs(v)

def test(pos,neg,cap,ops):
    started=time.monotonic()
    p=IDPool()
    sides=[[p.id() for _ in range(28)] for _ in range(4)]
    with Solver(name='cadical195') as s:
        for a in sides: s.append_formula(CardEnc.atmost(a,bound=cap,vpool=p).clauses)
        values=[]
        for row in pos+neg:
            bits=[p.id() for _ in range(4)]
            v=gate(s,p,ops[0],gate(s,p,ops[1],*bits[:2]),gate(s,p,ops[2],*bits[2:]))
            s.add_clause([v if row in pos else -v])
            values.append(bits)
        for i,x in enumerate(pos):
            for j,y in enumerate(neg,len(pos)):
                sep=x&~y
                for l in range(4):
                    s.add_clause([-values[i][l],values[j][l],
                                  *[sides[l][b] for b in range(28) if sep>>b&1]])
        s.conf_budget(15000)
        sat=s.solve_limited()
        result=dict(cap=cap,ops=ops,status={True:'SAT',False:'UNSAT',None:'UNKNOWN'}[sat],
                    conflicts=s.accum_stats()['conflicts'],seconds=time.monotonic()-started)
        if sat:
            model=set(s.get_model())
            result['supports']=[[i for i,v in enumerate(a) if v in model] for a in sides]
        return result

if __name__=='__main__':
    r=next(r for r in json.loads(Path('cones.json').read_text()) if r['prefix']==7)
    pos=[x for x in r['states'] if x.bit_count()==17]
    neg=[x for x in r['states'] if x.bit_count()==16]
    rows=[]
    for cap in [16,8]:
        for top in ['AND','OR']:
            for a,b in [('AND','AND'),('AND','OR'),('OR','OR')]:
                row=test(pos,neg,cap,[top,a,b])
                rows.append(row)
                print(cap,top,a,b,row['status'],round(row['seconds'],2),flush=True)
        if cap==16:
            assert not all(r['status']=='UNSAT' for r in rows)
    Path('two_level.json').write_text(json.dumps(rows,indent=1)+'\n')
