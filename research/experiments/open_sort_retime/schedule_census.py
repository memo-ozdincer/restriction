from collections import Counter
import gzip
import itertools
import json
from retime import HERE,Retime,events,target,counterexample

if __name__=='__main__':
    core=target()
    ev=events(27,core)
    variable=[i for i,e in enumerate(ev) if e['early']<e['late']]
    legal=[]
    for free in itertools.product(*[range(ev[i]['early'],ev[i]['late']+1) for i in variable]):
        times=[e['early'] for e in ev]
        for i,t in zip(variable,free):times[i]=t
        if all(times[p]<times[i] for i,e in enumerate(ev) for p in e['pred']):
            legal.append(free)
    s=Retime(28,core,0,7)
    rows=[]
    wins={}
    while True:
        ok,net=s.solve(200000)
        assert ok is not None
        if ok is False:break
        x=counterexample(28,net)
        if x is not None:
            rows.append(x)
            s.observe(x)
            continue
        values=set(s.s.get_model())
        key=tuple(next(t for t,v in s.when[i].items() if v in values) for i in variable)
        assert key in legal and key not in wins
        wins[key]=[[t,e] for t,l in enumerate(net) for e in l if 0 in e]
        s.s.add_clause([-s.when[i][t] for i,t in zip(variable,key)])
    assert len(legal)==len(set(legal))
    totals=[]
    for j,i in enumerate(variable):
        for t in sorted({key[j] for key in legal}):
            total=sum(k[j]==t for k in legal)
            live=sum(k[j]==t for k in wins)
            totals.append(dict(gate=ev[i]['edge'],time=t+1,possible=total,extendible=live))
    out=dict(gates=[ev[i]['edge'] for i in variable],times_zero_based=True,
             schedules=[dict(times=key,witness=wins.get(key)) for key in legal],
             inputs=rows,totals_one_based=totals)
    (HERE/'schedules.json.gz').write_bytes(gzip.compress(json.dumps(out).encode(),mtime=0))
    print(len(legal),len(wins),totals)
    s.s.delete()
