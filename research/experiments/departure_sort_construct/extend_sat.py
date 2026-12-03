import itertools,json,sys,time,random
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from pysat.formula import IDPool
from pysat.solvers import Solver
here=Path(__file__).resolve().parent;base=here.parent/'sort28_window';sys.path.insert(0,str(base))
from probe import counterexample,fixed,execute

class Star:
    def __init__(self,n,net,pos):
        self.n=n;self.pos=pos;self.pool=IDPool();self.s=Solver(name='cadical195')
        self.layers=[[(i+int(i>=pos),j+int(j>=pos)) for i,j in l] for l in net]
        self.choices=[]
        for l in self.layers:
            others=set(range(n))-{pos}-{u for pair in l for u in pair}
            options={i:self.pool.id() for i in [None,*sorted(others)]}
            self.s.add_clause(list(options.values()))
            for a,b in itertools.combinations(options.values(),2):self.s.add_clause([-a,-b])
            self.choices.append(options)

    def example(self,x):
        wires=[self.pool.id() for _ in range(self.n)]
        for i,v in enumerate(wires):self.s.add_clause([v if x>>i&1 else -v])
        for l,opts in zip(self.layers,self.choices):
            updated=fixed(self.s,self.pool,wires,[l])
            center=self.pos
            c=self.pool.id()
            for i,v in opts.items():
                if i is None:
                    a,b=wires[center],c
                    self.s.add_clause([-v,-a,b]);self.s.add_clause([-v,a,-b]);continue
                old=wires[i];other=self.pool.id()
                for cl in [[v,-old,other],[v,old,-other]]:self.s.add_clause(cl)
                a,b=wires[center],old;lo,hi=(c,other) if center<i else (other,c)
                for cl in [[-lo,a],[-lo,b],[lo,-a,-b],[hi,-a],[hi,-b],[-hi,a,b]]:
                    self.s.add_clause([-v,*cl])
                updated[i]=other
            updated[center]=c;wires=updated
        zeros=self.n-x.bit_count()
        for i,v in enumerate(wires):self.s.add_clause([-v if i<zeros else v])

    def candidate(self,lim=20000):
        self.s.conf_budget(lim)
        ok=self.s.solve_limited()
        if ok is not True:return ok,None
        model=set(self.s.get_model());g=[]
        for l,opts in zip(self.layers,self.choices):
            sel=next(i for i,v in opts.items() if v in model)
            g.append(l+([tuple(sorted((self.pos,sel)))] if sel is not None else []))
        return True,g

def check(task):
    n,net,pos=task
    t=time.monotonic();solver=Star(n,net,pos)
    trail=[]
    # Begin from unconstrained candidate; every constraint is an attested failing original input.
    for _ in range(120):
        ok,network=solver.candidate()
        if ok is not True:break
        x=counterexample(n,network)
        choices=[next((j if i==pos else i for i,j in l if i==pos or j==pos),None) for l in network]
        trail.append(dict(choices=choices,input=x))
        if x is None:break
        solver.example(x)
    status='unsat' if ok is False else ('unknown' if ok is None else ('sorted' if trail[-1]['input'] is None else 'cap'))
    result=dict(position=pos,status=status,candidates=trail,stats=solver.s.accum_stats(),seconds=time.monotonic()-t)
    solver.s.delete()
    return result

if __name__=='__main__':
    assert check((3,[[(0,1)],[],[]],1))['status']=='sorted'
    original=json.loads((base/'network.json').read_text())
    with ProcessPoolExecutor(6,mp_context=get_context('fork')) as ex:
        rows=list(ex.map(check,[(29,original,i) for i in range(29)]))
    (here/'extension_sat.json').write_text(json.dumps(rows))
    from collections import Counter
    print(Counter(r['status'] for r in rows),[len(r['candidates']) for r in rows],flush=True)
