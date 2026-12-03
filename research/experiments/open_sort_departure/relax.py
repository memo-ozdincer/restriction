import json,gzip
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from collections import Counter
from time import monotonic
from augment import job,Patch,setup,here,counterexample

def forb(task):
    rank,core,ban,samples=task
    t,edge=ban
    p=Patch(core,28,rank,7)
    e=tuple(a+(a>=rank) for a in edge)
    p.s.add_clause([-p.layers[t][1][e]])
    for x in samples:p.example(x)
    history=[]
    for _ in range(100):
        ok,net=p.proposal(50000)
        if ok is not True:break
        x=counterexample(28,net)
        added=[ [t,e] for t,(layer,(gates,_,_)) in enumerate(zip(net,p.layers)) for e in layer if e not in gates]
        history.append(dict(x=x,added=added))
        if x is None:break
        p.example(x)
    else:ok=None
    p.s.delete()
    return dict(rank=rank,status='unsat' if ok is False else 'unknown' if ok is None else 'sorted',history=history)

def deletion(task):
    rank,layer,edge,samples=task
    base,_=setup()
    base[layer].remove(edge)
    r=job((rank,base,samples,7))
    r.pop('seed_inputs')
    return dict(removed=[layer,edge],**r)

if __name__=='__main__':
    core,ban=setup()
    source=json.loads((here/'augment.json').read_text())
    samples={r['rank']:r['seed_inputs']+[h['input'] for h in r['history']] for r in source}
    with ProcessPoolExecutor(6,mp_context=get_context('fork')) as pool:
        rows=list(pool.map(forb,[(rank,core,ban,samples[rank]) for rank in range(28)]))
        (here/'forbidden.json').write_text(json.dumps(rows))
        print(Counter(r['status'] for r in rows),flush=True)
        tasks=[(rank,t,e,samples[rank]) for rank in range(28) for t,layer in enumerate(core) for e in layer]
        with gzip.open(here/'delete.jsonl.gz','wt') as f:
            counts=Counter()
            for n,r in enumerate(pool.map(deletion,tasks,chunksize=2),1):
                f.write(json.dumps(r)+'\n')
                counts[r['status']]+=1
                if n%300==0: print(n,counts,flush=True)
            print(n,counts,flush=True)
