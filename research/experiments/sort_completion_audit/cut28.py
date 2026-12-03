"""Independent SAT audit of the candidate four-layer suffix barrier."""
import itertools,json,sys,time
from pathlib import Path
from pysat.formula import IDPool
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType
from audit import network_output

folder=Path(__file__).resolve().parent
net=json.loads((folder.parent/'sort28_window/network.json').read_text())[:8]
states=next(r['states'] for r in json.loads((folder.parent/'sort28_window/cones.json').read_text()) if r['prefix']==8)
pool=IDPool()
start=time.perf_counter()
with Solver(name='cadical195') as solver:
    inputs=[pool.id() for _ in range(28)]
    wires=inputs.copy()
    for layer in net:
        for i,j in layer:
            a,b=wires[i],wires[j]
            lo,hi=pool.id(),pool.id()
            for bits in itertools.product((0,1),repeat=4):
                if tuple(sorted(bits[:2]))!=bits[2:]:
                    solver.add_clause([v if b==0 else -v for v,b in zip((a,b,lo,hi),bits)])
            wires[i],wires[j]=lo,hi
    preimages={}
    for out in states:
        assumptions=[v if (out>>i)&1 else -v for i,v in enumerate(wires)]
        assert solver.solve(assumptions=assumptions)
        true={v for v in solver.get_model() if v>0}
        witness=sum(1<<i for i,v in enumerate(inputs) if v in true)
        assert network_output(28,witness,net)==out
        preimages[out]=witness
channel=9
positive=[x for x in states if (x.bit_count()>=28-channel)]
negative=[x for x in states if (x.bit_count()<28-channel)]
def minimal(values):
    return [x for x in values if not any(y!=x and (x&y)==y for y in values)]
def solve_split(positives,negatives,bounds):
    # Each negative must be rejected by at least one child. That child must distinguish
    # its negative from every positive using a chosen input bit that is increased.
    p=IDPool()
    left=[p.id() for _ in range(28)]
    right=[p.id() for _ in range(28)]
    essential=set()
    with Solver(name='cadical195') as s:
        for child,cap in zip((left,right),bounds):
            for clause in CardEnc.atmost(child,bound=cap,vpool=p,encoding=EncType.seqcounter):
                s.add_clause(clause)
        diffs=[minimal(set(x&~y for x in positives)) for y in negatives]
        for ds in diffs:
            route=p.id()
            for mask in ds:
                indexes=[i for i in range(28) if (mask>>i)&1]
                s.add_clause([route]+[left[i] for i in indexes])
                s.add_clause([-route]+[right[i] for i in indexes])
                if len(indexes)==1:
                    essential.add(indexes[0])
        for i in essential:
            s.add_clause([left[i],right[i]])
        if bounds[0]==bounds[1] and essential:
            s.add_clause([left[min(essential)]]) # swap indistinguishable children as needed
        satisfiable=s.solve()
        record=dict(satisfiable=satisfiable,essential=sorted(essential),stats=s.accum_stats())
        if satisfiable:
            true=set(s.get_model())
            record["supports"]=[sum(1<<i for i,v in enumerate(side) if v in true) for side in (left,right)]
        return record
def limits(positive,negative,bounds=(8,8)):
    all_pos,all_neg=positive,negative
    positive=minimal(positive)
    negative=[x for x in negative if not any(y!=x and (y&x)==x for y in negative)]
    record=solve_split(positive,negative,bounds)
    if record['satisfiable']:
        for words,label in ((all_pos,True),(all_neg,False)):
            for x in words:
                out=all(any(y & mask & ~x == 0 for y in positive) for mask in record['supports'])
                assert out==label
    return record
positive=list(positive);negative=list(negative)
analysis=dict(AND=limits(positive,negative),
              OR=limits([((1<<28)-1)^x for x in negative],[((1<<28)-1)^x for x in positive]))
assert all(not k['satisfiable'] for k in analysis.values())
result=dict(channel=channel,rows=len(preimages),seconds=time.perf_counter()-start,analysis=analysis,preimages=preimages)
(folder/'cut28.json').write_text(json.dumps(result,indent=2)+'\n')
print({k:v for k,v in result.items() if k!='preimages'},flush=True)

expanded={}
for mode,pos,neg in (('AND',positive,negative),('OR',[((1<<28)-1)^x for x in negative],[((1<<28)-1)^x for x in positive])):
    expanded[mode]={}
    for cap in range(9,29):
        answer=limits(pos,neg,(8,cap))
        expanded[mode][cap]=answer
        if answer['satisfiable']:
            print(mode,cap,answer)
            break
(folder/'cut28_expanded.json').write_text(json.dumps(expanded,indent=2)+'\n')

# Remove dominated rows, then attempt each remaining deletion. Feasibility of a
# deletion persists as later constraints are removed.
full=(1<<28)-1
rows=sorted(minimal(positive)+[full^x for x in minimal([full^x for x in negative])])
def both(keep):
    pos=[x for x in keep if x.bit_count()>=28-channel]
    neg=[x for x in keep if x.bit_count()<28-channel]
    bymode={}
    for mode,p,n in [('AND',pos,neg),('OR',[full^x for x in neg],[full^x for x in pos])]:
        ans=limits(p,n)
        if ans['satisfiable']:
            bymode[mode]=ans['supports']
    return bymode
for x in rows.copy():
    remaining=[y for y in rows if y!=x]
    if not both(remaining):
        rows=remaining
assert not both(rows)
relaxations={x:both([y for y in rows if y!=x]) for x in rows}
assert all(relaxations.values())
kern=dict(rows=rows,preimages={x:preimages[x] for x in rows},drop_one_supports=relaxations)
(folder/'cut28_core.json').write_text(json.dumps(kern,indent=2)+'\n')
print('remaining rows',len(rows))
