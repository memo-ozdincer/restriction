"""Exact completion of a comparator DAG under arbitrary precedence-preserving retiming."""
import itertools
import json
import sys
import time
from pathlib import Path
from multiprocessing import get_context

from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'departure_sort_construct'
sys.path.insert(0,str(OLD))
from inverse import restrict
from prepare import counterexample

def events(n,core):
    last=[None]*n
    ev=[]
    for t,layer in enumerate(core):
        for a,b in layer:
            deps=[i for i in (last[a],last[b]) if i is not None]
            g=len(ev)
            ev.append(dict(edge=(a,b),pred=deps,t=t))
            last[a]=last[b]=g
    for e in ev:
        e['early']=max((ev[p]['early']+1 for p in e['pred']),default=0)
        e['late']=len(core)-1
    for e in reversed(ev):
        for p in e['pred']:
            ev[p]['late']=min(ev[p]['late'],e['late']-1)
    return ev

class Retime:
    def __init__(self,n,core,rank,cap,name='cadical195',directional=False,sink=None):
        self.n,self.core,self.rank=n,core,rank
        self.events=events(n-1,core)
        depth=len(core)
        self.pool=IDPool()
        self.s=Solver(name=name) if sink is None else sink
        self.slots=[[] for _ in core]
        self.when=[]
        self.contact=[]
        lift=lambda i:i+int(i>=rank)
        for e in self.events:
            a,b=map(lift,e['edge'])
            opts={}
            for t in range(e['early'],e['late']+1):
                v=self.pool.id()
                self.slots[t].append((v,a,b))
                opts[t]=v
            self.one(opts.values())
            for p in e['pred']:
                for t,v in opts.items():
                    for u,w in self.when[p].items():
                        if t<=u:self.s.add_clause([-v,-w])
            self.when.append(opts)
        for t,slot in enumerate(self.slots):
            forced={lift(i) for e in self.events if e['early']==t==e['late'] for i in e['edge']}
            opts={}
            for i in range(n):
                if i==rank or i in forced:continue
                a,b=sorted([i,rank])
                pairs=[(a,b),(b,a)] if directional else [(a,b)]
                for pair in pairs:
                    v=self.pool.id()
                    opts[pair]=v
                    slot.append((v,*pair))
            self.contact.append(opts)
            for i in range(n):
                self.at_most_one([v for v,a,b in slot if i in (a,b)])
        self.s.append_formula(CardEnc.atmost([v for o in self.contact for v in o.values()],bound=cap,vpool=self.pool).clauses)

    def at_most_one(self,vs):
        for a,b in itertools.combinations(vs,2):self.s.add_clause([-a,-b])

    def one(self,values):
        vs=list(values)
        self.s.add_clause(vs)
        self.at_most_one(vs)

    def observe(self,x):
        prev=[self.pool.id() for _ in range(self.n)]
        for i,v in enumerate(prev):self.s.add_clause([v if x>>i&1 else -v])
        for slot in self.slots:
            new=[self.pool.id() for _ in prev]
            incident=[[] for _ in prev]
            for sel,a,b in slot:
                i,j=prev[a],prev[b]
                lo,hi=new[a],new[b]
                for clause in [[-lo,i],[-lo,j],[lo,-i,-j],[hi,-i],[hi,-j],[-hi,i,j]]:
                    self.s.add_clause([-sel,*clause])
                incident[a].append(sel)
                incident[b].append(sel)
            for old,out,used in zip(prev,new,incident):
                self.s.add_clause([*used,-old,out])
                self.s.add_clause([*used,old,-out])
            prev=new
        for i,v in enumerate(prev):self.s.add_clause([v if i>=self.n-x.bit_count() else -v])

    def solve(self,limit):
        self.s.conf_budget(limit)
        status=self.s.solve_limited()
        if status is not True:return status,None
        model=set(self.s.get_model())
        return True,[[(a,b) for v,a,b in slot if v in model] for slot in self.slots]

def target(full=False):
    net,_=restrict(8)
    if not full:net[6].remove([0,4])
    return net

def probe(task):
    rank,cap=task
    start=time.monotonic()
    s=Retime(28,target(),rank,cap)
    raw=[]
    winner=None
    while len(raw)<80 and time.monotonic()-start<25:
        status,net=s.solve(10000)
        if status is not True:
            verdict='unsat' if status is False else 'conflict_limit'
            break
        x=counterexample(28,net)
        if x is None:
            winner=net
            verdict='sorted'
            break
        assert x not in [r['input'] for r in raw]
        raw.append(dict(input=x,candidate=net))
        s.observe(x)
    else:verdict='iteration_or_time_limit'
    counts=s.s.accum_stats()
    s.s.delete()
    return dict(rank=rank,cap=cap,result=verdict,raw=raw,network=winner,seconds=time.monotonic()-start,stats=counts)

if __name__=='__main__':
    import gzip
    from collections import Counter
    e=events(27,target())
    print('movable',sum(v['early']!=v['late'] for v in e),'gates from',len(e),flush=True)
    with get_context('fork').Pool(5) as workers:
        for cap in [6,7]:
            rr=list(workers.imap_unordered(probe,[(r,cap) for r in range(28)]))
            rr.sort(key=lambda r:r['rank'])
            (HERE/f'cap{cap}.json.gz').write_bytes(gzip.compress(json.dumps(rr).encode(),mtime=0))
            print(cap,Counter(r['result'] for r in rr),flush=True)
