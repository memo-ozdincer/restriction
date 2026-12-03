import gzip
import json
import time
from collections import Counter
from multiprocessing import get_context
from retime import HERE, Retime, target, counterexample

def untangle(net,n):
    wire=list(range(n))
    result=[]
    for layer in net:
        standard=[]
        for a,b in layer:
            x,y=wire[a],wire[b]
            standard.append(sorted((x,y)))
            if x>y:wire[a],wire[b]=y,x
        result.append(standard)
    return result,wire

def run(args):
    rank,cap,full,directional,moved,history=args
    start=time.monotonic()
    s=Retime(28,target(full),rank,cap,directional=directional)
    if moved is not None:
        from pysat.card import CardEnc
        original=[-when[e['t']] for e,when in zip(s.events,s.when) if len(when)>1]
        s.s.append_formula(CardEnc.atmost(original,bound=moved,vpool=s.pool).clauses)
    for x in history:s.observe(x)
    raw=[]; win=None
    while len(raw)<80 and time.monotonic()-start<25:
        status,net=s.solve(10000)
        if status is not True:
            msg='unsat' if status is False else 'conflict_limit'
            break
        # Scalar/SAT verifier must preserve logical comparator orientation.
        x=counterexample(28,net)
        if x is None:
            win,wire=untangle(net,28)
            assert wire==list(range(28)) and counterexample(28,win) is None
            msg='sorted'
            break
        raw.append(dict(input=x,network=net))
        s.observe(x)
    else:msg='iteration_or_time_limit'
    s.s.delete()
    return dict(rank=rank,cap=cap,full=full,directional=directional,moved=moved,seed_rows=history,
                raw=raw,solution=win,result=msg,seconds=time.monotonic()-start)

if __name__=='__main__':
    seeds=[list(dict.fromkeys(t['input'] for t in r['raw'])) for r in json.loads(gzip.decompress((HERE/'cap6.json.gz').read_bytes()))]
    tasks=[(r,5,True,False,None,seeds[r]) for r in range(28)]
    tasks += [(0,6,True,False,None,[])]
    tasks += [(0,7,False,False,m,seeds[0]) for m in range(3)]
    for full,cap in [(False,6),(True,5)]:
        tasks.extend((r,cap,full,True,None,seeds[r]) for r in range(28))
    with get_context('fork').Pool(5) as workers:out=list(workers.imap_unordered(run,tasks))
    out.sort(key=lambda r:(r['directional'],r['full'],r['cap'],r['rank'],str(r['moved'])))
    (HERE/'broad.json.gz').write_bytes(gzip.compress(json.dumps(out).encode(),mtime=0))
    print(Counter((r['directional'],r['full'],r['cap'],r['result']) for r in out))
