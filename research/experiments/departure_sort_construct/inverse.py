import json,sys,itertools
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pysat.card import CardEnc
from extend_sat import Star
from prepare import counterexample
here=Path(__file__).resolve().parent
original=json.loads((here.parent/'sort28_window/network.json').read_text())

def restrict(pos):
    ids=iter(range(27))
    wires=[-1 if i==pos else next(ids) for i in range(28)]
    core=[];path=[]
    for layer in original:
        new=[]; extra=None
        for i,j in layer:
            a,b=wires[i],wires[j]
            if min(a,b)<0: extra=max(a,b)
            else:new.append(sorted([a,b]))
            wires[i],wires[j]=sorted([a,b])
        core.append(new);path.append(extra)
    return core,path

def expand(base,rank,path):
    lift=lambda i:i+int(i>=rank)
    out=[[(lift(i),lift(j)) for i,j in l] for l in base]
    for t,a in enumerate(path):
        if a is not None:out[t].append(tuple(sorted((rank,lift(a)))))
    return out

def row(task):
    base,rank,cap=task
    s=Star(28,base,rank)
    if cap is not None:
        s.s.append_formula(CardEnc.atmost([-o[None] for o in s.choices],bound=cap,vpool=s.pool).clauses)
    tests=[]
    for _ in range(120):
        status,net=s.candidate(20000)
        if status is not True:break
        x=counterexample(28,net)
        tests.append(dict(x=x,edges=[next((a if b==rank else b for a,b in l if rank in (a,b)),None) for l in net]))
        if x is None:break
        s.example(x)
    result='unsat' if status is False else ('capped' if status is None or tests[-1]['x'] is not None else 'sorted')
    s.s.delete()
    return dict(rank=rank,cap=cap,result=result,tests=tests)

if __name__=='__main__':
    core,path=restrict(8);assert sum(map(len,core))==153
    full=expand(core,0,path)
    assert sum(map(len,full))==159 and counterexample(28,full) is None
    unused=[]
    for t,l in enumerate(core):
        for edge in l:
            trial=[layer.copy() for layer in core];trial[t].remove(edge)
            if counterexample(27,trial) is None:unused.append((t,edge))
    assert len(unused)==1
    t,e=unused[0];pruned=[l.copy() for l in core];pruned[t].remove(e)
    bad=counterexample(28,expand(pruned,0,path))
    with ProcessPoolExecutor(6,mp_context=get_context('fork')) as ex:
        result=list(ex.map(row,[(pruned,r,cap) for cap in [6,None] for r in range(28)]))
    summary=dict(control=full,pin=8,path=path,redundant=unused,restored_missing_gate_counterexample=bad,rows=result)
    (here/'inverse.json').write_text(json.dumps(summary))
    from collections import Counter
    print(Counter((r['cap'],r['result']) for r in result),bad,flush=True)
