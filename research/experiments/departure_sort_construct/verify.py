"""Replay the final width-extension lower bounds with a separate truth-table encoding."""
import itertools,json,subprocess,tempfile
from pathlib import Path
from pysat.solvers import Solver
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
from inverse import restrict,here
from probe import execute
from adjudicate import read

def feasible(net,rank,xs,cap,n=28):
    """Selectors choose complete concrete layers. Encode their transitions with truth-table implications."""
    p=IDPool(); solver=Solver(name='glucose4')
    lift=lambda i:i+int(rank<=i)
    options=[];uses=[]
    for layer in net:
        base=[(lift(a),lift(b)) for a,b in layer]
        free=set(range(n))-{rank}-{i for pair in base for i in pair}
        alts=[(p.id(),base)]
        alts.extend((p.id(),base+[tuple(sorted((i,rank)))]) for i in sorted(free))
        selectors=[v for v,_ in alts];solver.add_clause(selectors)
        for a,b in itertools.combinations(selectors,2):solver.add_clause([-a,-b])
        uses.append(-selectors[0]);options.append(alts)
    if cap is not None:
        solver.append_formula(CardEnc.atmost(uses,bound=cap,vpool=p,encoding=EncType.totalizer).clauses)
    for x in xs:
        z=[p.id() for _ in range(n)]
        for j,v in enumerate(z):solver.add_clause([v if x>>j&1 else -v])
        for alts in options:
            out=[p.id() for _ in range(n)]
            for opt,pairs in alts:
                switched=set()
                for a,b in pairs:
                    switched.update((a,b))
                    for av,bv in itertools.product(range(2),repeat=2):
                        cond=[-opt,-z[a] if av else z[a],-z[b] if bv else z[b]]
                        solver.add_clause(cond+[out[a] if av&bv else -out[a]])
                        solver.add_clause(cond+[out[b] if av|bv else -out[b]])
                for j in set(range(n))-switched:
                    solver.add_clause([-opt,-z[j],out[j]])
                    solver.add_clause([-opt,z[j],-out[j]])
            z=out
        for j,v in enumerate(z):solver.add_clause([v if j>=n-x.bit_count() else -v])
    sat=solver.solve();solver.delete()
    return sat

def exhaustive(net,n):
    text=f'{n} {len(net)}\n'+'\n'.join(str(len(l))+' '+' '.join(f'{a} {b}' for a,b in l) for l in net)+'\n'
    with tempfile.NamedTemporaryFile(mode='w') as f:
        f.write(text);f.flush()
        subprocess.run(['/tmp/rrl-dsc-verify',f.name,'1'],check=True)
    return 2**n

if __name__=='__main__':
    first=json.loads((here/'inverse.json').read_text());tight=json.loads((here/'inverse_minimum.json').read_text())
    extra=json.loads((here/'redundant.json').read_text())
    core,_=restrict(8);small=[l.copy() for l in core];(lvl,edge),=first['redundant'];small[lvl].remove(edge)
    tasks=[];positive=[]
    for r in extra['rows']:
        if r['tag']=='official' and r['cap']==5:tasks.append(('parent',core,r,5))
    for rank in range(28):
        suitable=[r for r in first['rows']+tight if r['rank']==rank and r['result']=='unsat' and r['cap'] in (None,7)]
        assert suitable
        tasks.append(('pruned',small,suitable[0],7))
    rows=[]
    for name,net,r,cap in tasks:
        xs=[t['x'] for t in r['tests']];assert xs and None not in xs
        assert not feasible(net,r['rank'],xs,cap)
        rows.append([name,r['rank'],cap,len(xs)])
    positive.extend([['root28',exhaustive(read('28')[1],28)],['root27',exhaustive(small,27)],
                     ['restored159',exhaustive(first['control'],28)]])
    for r in tight:
        if 'net' in r:positive.append([f"rank{r['rank']}",exhaustive(r['net'],28)])
    x=first['restored_missing_gate_counterexample'];control=first['control']
    intermediate=execute(x,control[:lvl])
    edited=[l.copy() for l in control];pair=[i+1 for i in edge];edited[lvl].remove(pair)
    witness=dict(input=x,weight=x.bit_count(),layer=lvl+1,pair=pair,
             pair_values=[(intermediate>>i)&1 for i in pair],good=execute(x,control),bad=execute(x,edited))
    result=dict(lower_bounds=rows,positive=positive,witness=witness)
    (here/'verification.json').write_text(json.dumps(result,indent=1))
    print(len(rows),positive,witness,flush=True)
