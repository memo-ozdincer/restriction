import gzip
import json
import time
from collections import Counter
from multiprocessing import get_context
from retime import HERE, Retime, target, counterexample
from broader import untangle
from probe import execute

def lifted(x,rank,b):
    low=(1<<rank)-1
    return (x&low)|((x&~low)<<1)|(b<<rank)

def solve(args):
    ix,t,j,rank,bad,prior=args
    core=target()
    edge=core[t].pop(j)
    seed=list(dict.fromkeys([lifted(bad,rank,b) for b in [0,1]]+prior))
    start=time.monotonic()
    s=Retime(28,core,rank,7,directional=True)
    for x in seed:s.observe(x)
    rows=[]
    while len(rows)<40 and time.monotonic()-start<3:
        status,net=s.solve(2500)
        if status is not True:
            verdict='unsat' if status is False else 'conflict_limit'
            break
        x=counterexample(28,net)
        if x is None:
            win,wire=untangle(net,28)
            assert wire==list(range(28)) and counterexample(28,win) is None
            (HERE/f'winner-{ix}-{rank}.json').write_text(json.dumps(win))
            verdict='sorted'
            break
        assert x not in rows and x not in seed
        rows.append(x);s.observe(x)
    else:verdict='time_or_round_limit'
    stats=s.s.accum_stats()
    s.s.delete()
    return dict(gate=ix,layer=t,edge=edge,rank=rank,seed=seed,rows=rows,result=verdict,
                conflicts=stats['conflicts'],seconds=time.monotonic()-start)

if __name__=='__main__':
    core=target()
    hints=json.loads(gzip.decompress((HERE/'cap6.json.gz').read_bytes()))
    tasks=[]
    ix=0
    for t,layer in enumerate(core):
        for j,edge in enumerate(layer):
            red=target();red[t].pop(j)
            bad=counterexample(27,red)
            assert bad is not None
            for r in range(28):
                prior=[v['input'] for v in hints[r]['raw'][:2]]
                tasks.append((ix,t,j,r,bad,prior))
            ix+=1
    counts=Counter()
    with gzip.open(HERE/'deletions.jsonl.gz','wt') as f,get_context('fork').Pool(5) as pool:
        for row in pool.imap_unordered(solve,tasks,chunksize=3):
            counts[row['result']]+=1
            f.write(json.dumps(row)+'\n')
            if row['result']=='sorted':break
    print(counts)
