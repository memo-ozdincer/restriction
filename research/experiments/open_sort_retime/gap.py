import gzip
import json
from retime import HERE,Retime,target,counterexample

def test(kind,t0,wire):
    s=Retime(28,target(),0,7)
    gap=[next(i for i,e in enumerate(s.events) if e['edge']==edge and e['early']!=e['late']) for edge in [(0,3),(0,1)]]
    if kind=='gap':
        for l,vl in s.when[gap[0]].items():
            for r,vr in s.when[gap[1]].items():
                for t in range(l+1,r):
                    v=s.contact[t].get((0,1))
                    if v:s.s.add_clause([-vl,-vr,-v])
    else:
        for t,opts in enumerate(s.contact):
            if kind=='partner' or t==t0:
                if (0,wire) in opts:s.s.add_clause([-opts[0,wire]])
    history=[]
    net=None
    for _ in range(100):
        ok,net=s.solve(100000)
        if ok is not True:
            result='unsat' if ok is False else 'conflict_limit'
            break
        x=counterexample(28,net)
        if x is None:
            result='sorted';break
        s.observe(x);history.append(x)
    else:result='round_limit'
    s.s.delete()
    return dict(kind=kind,layer=t0+1 if t0 is not None else None,wire=wire,result=result,
                inputs=history,solution=net if result=='sorted' else None)

if __name__=='__main__':
    witness=json.loads((HERE/'witness.json').read_text())
    contacts=[(t-1,b) for t,(a,b) in witness['contacts']]
    tests=[('gap',None,1)]+[('contact',t,b) for t,b in contacts]+[('partner',None,b) for b in sorted({b for t,b in contacts})]
    rows=[test(*spec) for spec in tests]
    (HERE/'gap.json').write_text(json.dumps(rows)+'\n')
    print([(r['kind'],r['layer'],r['wire'],r['result']) for r in rows])
