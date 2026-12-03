import gzip
import hashlib
import itertools
import json
from collections import Counter
from multiprocessing import get_context
from pathlib import Path
import time
from retime import HERE,Retime,target,counterexample
from broader import untangle
from reduce import pack
from probe import execute

def matchings(wires):
    if not wires:
        yield ();return
    x,*rest=wires
    yield from matchings(rest)
    for y in rest:
        for tail in matchings([v for v in rest if v!=y]):
            yield ((x,y),*tail)

def motifs(core):
    # Group wires by connected component of the union of edges in the window.
    for depth in [2,3,4]:
        for t in range(len(core)-depth+1):
            groups=[{x} for x in range(27)]
            for layer in core[t:t+depth]:
                for a,b in layer:
                    connected=[g for g in groups if a in g or b in g]
                    c=set.union(*connected)
                    groups=[g for g in groups if not(g&c)]+[c]
            for g in groups:
                if len(g) not in (3,4):continue
                wires=sorted(g)
                local=[[(wires.index(a),wires.index(b)) for a,b in layer if a in g] for layer in core[t:t+depth]]
                size=sum(map(len,local))
                if 3<=size<=7 and local[0] and local[-1]:
                    yield t,wires,local

def alternatives(core):
    orig=pack(27,[e for layer in core for e in layer])
    seen={}
    inventory=[]
    for t,wires,local in motifs(core):
        depth=len(local);size=sum(map(len,local));n=len(wires)
        truth=[execute(x,local) for x in range(1<<n)]
        opts=list(matchings(list(range(n))))
        matched=0
        for layers in itertools.product(opts,repeat=depth):
            if sum(map(len,layers))!=size:continue
            if any(execute(x,layers)!=expected for x,expected in enumerate(truth)):continue
            matched+=1
            new=[l.copy() for l in core]
            for j,row in enumerate(layers):
                new[t+j]=[e for e in new[t+j] if e[0] not in wires]+[[wires[a],wires[b]] for a,b in row]
            key=pack(27,[e for layer in new for e in layer])
            if key==orig:continue
            digest=hashlib.sha256(json.dumps(key).encode()).hexdigest()
            seen.setdefault(digest,dict(t=t,wires=wires,old=local,new=layers,core=new,key=digest))
        inventory.append(dict(t=t,wires=wires,old=local,equivalents=matched))
    return inventory,seen

def solve(params):
    row,rank,seed=params
    start=time.monotonic();s=Retime(28,row['core'],rank,6,directional=True)
    examples=seed.copy()
    for x in seed:s.observe(x)
    for _ in range(80):
        ok,net=s.solve(10000)
        if ok is not True:
            result='unsat' if ok is False else 'conflict_limit';break
        x=counterexample(28,net)
        if x is None:
            win,wire=untangle(net,28)
            assert wire==list(range(28)) and counterexample(28,win) is None
            (HERE/f"rewrite-winner-{row['key']}-{rank}.json").write_text(json.dumps(win))
            result='sorted';break
        examples.append(x);s.observe(x)
        if time.monotonic()-start>25:
            result='time_limit';break
    else:result='round_limit'
    s.s.delete()
    return dict(key=row['key'],rank=rank,examples=examples,result=result,seconds=time.monotonic()-start)

if __name__=='__main__':
    inventory,all_rows=alternatives(target())
    chosen=[all_rows[k] for k in sorted(all_rows)[:32]]
    print(len(inventory),len(all_rows),len(chosen),flush=True)
    for r in chosen:assert counterexample(27,r['core']) is None
    seeds=json.loads(gzip.decompress((HERE/'cap6.json.gz').read_bytes()))
    tasks=[(r,j,[v['input'] for v in seeds[j]['raw']]) for r in chosen for j in range(28)]
    with get_context('fork').Pool(4) as pool:out=list(pool.imap_unordered(solve,tasks,chunksize=3))
    result=dict(inventory=inventory,variants=len(all_rows),chosen=chosen,results=out)
    (HERE/'rewrites.json.gz').write_bytes(gzip.compress(json.dumps(result).encode(),mtime=0))
    print(Counter(r['result'] for r in out))
