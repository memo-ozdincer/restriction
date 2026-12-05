"""Independent QF-LIA shape proof and QF-BV circuit checks for registered witnesses."""
import json
import z3 as z

def partitions():
    # With at most two surplus writes, no changed row can have >=4
    # writes and no unchanged row can have >=3. "large" counts either case.
    c2,c3,u2,large=z.Ints('c2 c3 u2 large')
    solver=z.Solver()
    solver.add(*(x>=0 for x in (c2,c3,u2,large)),c2+2*c3+2*u2+3*large<=2)
    shapes=[(0,0,0),(1,0,0),(2,0,0),(0,1,0),(0,0,1)]
    solver.add(z.Not(z.Or(*[z.And(c2==a,c3==b,u2==c,large==0) for a,b,c in shapes])))
    assert solver.check()==z.unsat

def circuit(target,k):
    n=len(target)
    solver=z.SolverFor('QF_BV');solver.set(timeout=90000)
    state=[z.BitVecVal(1<<i,n) for i in range(n)]
    for t in range(k):
        # A zero target selector is a no-op. Nonzero masks are one-hot.
        c=z.BitVec('c'+str(t),n); dst=z.BitVec('t'+str(t),n)
        solver.add(c!=0,c&(c-1)==0,dst&(dst-1)==0,c&dst==0)
        src=z.BitVecVal(0,n)
        for i,v in enumerate(state):
            src=src|z.If(z.Extract(i,i,c)==1,v,z.BitVecVal(0,n))
        state=[v^z.If(z.Extract(i,i,dst)==1,src,z.BitVecVal(0,n)) for i,v in enumerate(state)]
    solver.add(*(v==x for v,x in zip(state,target)))
    return str(solver.check())
partitions()
tests=[]
for packed,k in [(17052714,6),(20291021,7)]:
    rows=[(packed>>(i*5))&31 for i in range(5)]
    verdict=[circuit(rows,b) for b in (k-1,k)]
    assert verdict==['unsat','sat'],(rows,verdict)
    tests.append(dict(rows=rows,distance=k,verdict=verdict))
print(json.dumps(dict(z3=z.get_version_string(),shapes='unsat',witnesses=tests)))
