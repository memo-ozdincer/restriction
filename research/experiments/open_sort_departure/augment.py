"""Synthesize up to six arbitrary additional comparators in any unused layer slots."""
import gzip
import itertools
import json
from pathlib import Path
from collections import Counter
from time import monotonic
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from rank_census import setup,prior
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver
from prepare import counterexample

here=Path(__file__).resolve().parent
def compare(s,lo,hi,a,b,guard=[]):
    for c in [[-lo,a],[-lo,b],[lo,-a,-b],[hi,-a],[hi,-b],[-hi,a,b]]:
        s.add_clause(guard+c)

def merge(s,v,a,b,guard=[]):
    for c in [[v,-a],[v,-b],[-v,a,b]]:s.add_clause(guard+c)

class Patch:
    def __init__(self,core,n,rank,cap):
        self.n=n
        self.p=IDPool()
        self.s=Solver(name='cadical195')
        self.layers=[]
        selected=[]
        for layer in core:
            fixed=[(a+(a>=rank),b+(b>=rank)) for a,b in layer]
            free=sorted(set(range(n))-{i for edge in fixed for i in edge})
            optional={edge:self.p.id() for edge in itertools.combinations(free,2)}
            incident={i:[v for e,v in optional.items() if i in e] for i in free}
            for opts in incident.values():
                for a,b in itertools.combinations(opts,2):self.s.add_clause([-a,-b])
            self.layers.append((fixed,optional,incident))
            selected.extend(optional.values())
        if cap < len(selected):
            self.s.append_formula(CardEnc.atmost(selected,bound=cap,vpool=self.p).clauses)
        self.selected=selected
        for reverse in [False,True]:
            wires=self.constants(1<<rank)
            for layer in (reversed(self.layers) if reverse else self.layers):
                wires=self.transition(wires,layer,True)
            for w in wires:self.s.add_clause([w])

    def constants(self,x):
        wires=[self.p.id() for _ in range(self.n)]
        for i,v in enumerate(wires):self.s.add_clause([v if (x>>i)&1 else -v])
        return wires

    def transition(self,wires,layer,reach=False):
        fixed,optional,incident=layer
        out=[self.p.id() for _ in wires]
        for a,b in fixed:
            if reach:
                for k in [a,b]:merge(self.s,out[k],wires[a],wires[b])
            else:compare(self.s,out[a],out[b],wires[a],wires[b])
        for (a,b),e in optional.items():
            if reach:
                for k in [a,b]:merge(self.s,out[k],wires[a],wires[b],[-e])
            else:compare(self.s,out[a],out[b],wires[a],wires[b],[-e])
        for i,opts in incident.items():
            self.s.add_clause(opts+[-out[i],wires[i]])
            self.s.add_clause(opts+[out[i],-wires[i]])
        return out

    def example(self,x):
        wires=self.constants(x)
        for layer in self.layers:wires=self.transition(wires,layer)
        for i,v in enumerate(wires):
            self.s.add_clause([v if i>=self.n-x.bit_count() else -v])

    def proposal(self,limit):
        self.s.conf_budget(limit)
        ok=self.s.solve_limited()
        if ok is not True:return ok,None
        model=set(self.s.get_model())
        return ok,[list(fixed)+[e for e,v in opts.items() if v in model] for fixed,opts,inc in self.layers]

def job(args):
    rank,core,seedxs,cap=args
    started=monotonic()
    p=Patch(core,28,rank,cap)
    for x in seedxs:p.example(x)
    history=[]
    for _ in range(60):
        ok,net=p.proposal(10000)
        if ok is not True:break
        x=counterexample(28,net)
        added=[ [i,e] for i,(l,(fixed,_,_)) in enumerate(zip(net,p.layers)) for e in l if e not in fixed]
        history.append(dict(input=x,added=added))
        if x is None:break
        p.example(x)
        if p.s.accum_stats()['conflicts']>=60000:
            ok=None
            break
    else:ok=None
    result=dict(rank=rank,cap=cap,optional=len(p.selected),seed_inputs=seedxs,history=history,status='unsat' if ok is False else 'unknown' if ok is None else 'sorted',seconds=monotonic()-started,solver=p.s.accum_stats())
    p.s.delete()
    return result

if __name__=='__main__':
    core,_=setup()
    old=json.loads((prior/'inverse.json').read_text())
    xs={r['rank']:[t['x'] for t in r['tests'] if t['x'] is not None] for r in old['rows'] if r['cap']==6}
    runs=[(rank,core,xs[rank],6) for rank in range(28)]
    # Positive control: assert a known 159-gate circuit inside the same template with cap seven.
    rank=0;p=Patch(core,28,rank,7)
    known=old['control']
    added=0
    for l,(fixed,opts,_) in zip(known,p.layers):
        actual=set(map(tuple,l));assert set(fixed)<=actual
        for e,v in opts.items():
            p.s.add_clause([v if e in actual else -v])
            added+=int(e in actual)
    assert added==7
    for x in xs[rank]:p.example(x)
    ok,net=p.proposal(10000)
    assert ok and counterexample(28,net) is None
    p.s.delete()
    with ProcessPoolExecutor(6,mp_context=get_context('fork')) as ex:
        rows=list(ex.map(job,runs))
    print(Counter(r['status'] for r in rows),sum(r['seconds'] for r in rows),flush=True)
    (here/'augment.json').write_text(json.dumps(rows))
