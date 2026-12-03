import gzip
import json
import time
from multiprocessing import get_context
from broader import untangle
from retime import HERE,Retime,target,counterexample

def complete(params):
    old,examples=params
    core=target();core[old['layer']].remove(old['edge'])
    rank=old['rank'];s=Retime(28,core,rank,7,directional=True)
    xs=list(dict.fromkeys(examples))
    for x in xs:s.observe(x)
    start=time.monotonic()
    extra=[]
    for _ in range(80):
        ok,net=s.solve(50000)
        if ok is not True:
            status='unsat' if ok is False else 'conflict_limit';break
        x=counterexample(28,net)
        if x is None:
            win,wire=untangle(net,28)
            assert wire==list(range(28)) and counterexample(28,win) is None
            (HERE/f"winner-{old['gate']}-{rank}.json").write_text(json.dumps(win))
            status='sorted';break
        s.observe(x);extra.append(x)
        if time.monotonic()-start>30:
            status='time_limit';break
    else:status='round_limit'
    s.s.delete()
    return dict(gate=old['gate'],rank=rank,examples=xs,extra=extra,result=status)

if __name__=='__main__':
    panel=[json.loads(l) for l in gzip.open(HERE/'deletions.jsonl.gz','rt')]
    plans=[]
    for row in panel:
        if row['result']=='unsat':continue
        local=[x for other in panel if other['gate']==row['gate'] and abs(other['rank']-row['rank'])==1 for x in other['rows']]
        plans.append((row,row['seed']+row['rows']+local))
    with get_context('fork').Pool(3) as pool:results=pool.map(complete,plans)
    print([(r['gate'],r['rank'],r['result']) for r in results])
    (HERE/'resolved.json').write_text(json.dumps(results)+'\n')
