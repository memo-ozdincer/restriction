import json
from pysat.solvers import Solver
from audit import design
from rank_census import setup,here
from probe import execute

def possible(core,ban,xs):
    cnf=design(core,0,7,ban,xs)
    with Solver(name='glucose4',bootstrap_with=cnf.clauses) as s:
        ok=s.solve()
        if not ok:return None
        model=set(s.get_model())
    # Encoding creates the partner variables contiguously before any sample variables.
    cur=1;net=[];added=[]
    for t,l in enumerate(core):
        fixed=[(a+1,b+1) for a,b in l]
        free=sorted(set(range(28))-{i for e in fixed for i in e})
        extra=[]
        for i in free:
            for j in free:
                if i<j and cur in model:extra.append((i,j))
                cur+=1
        net.append(fixed+extra)
        added.extend([[t,e] for e in extra])
    assert len(added)<=7
    for x in xs:
        assert execute(x,net)==((1<<x.bit_count())-1)<<(28-x.bit_count())
    return net,added

if __name__=='__main__':
    base,ban=setup()
    a=json.loads((here/'augment.json').read_text())[0];b=json.loads((here/'forbidden.json').read_text())[0]
    rows=list(dict.fromkeys(a['seed_inputs']+[h['input'] for h in a['history']]+[h['x'] for h in b['history']]))
    assert possible(base,ban,rows) is None
    for x in rows.copy():
        trial=[y for y in rows if y!=x]
        if possible(base,ban,trial) is None:rows=trial
    witnesses=[]
    for x in rows:
        net,added=possible(base,ban,[y for y in rows if y!=x])
        out=execute(x,net)
        assert out!=((1<<x.bit_count())-1)<<(28-x.bit_count())
        witnesses.append(dict(omit=x,added=added,wrong_output=out))
    (here/'minimal_rank0.json').write_text(json.dumps(dict(inputs=rows,drop_one=witnesses)))
    print(len(rows),rows)
