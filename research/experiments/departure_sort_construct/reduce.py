from pathlib import Path
import json,itertools,random,time,hashlib,sys,gzip
from collections import Counter
from pysat.solvers import Solver
here=Path(__file__).resolve().parent
base=here.parent/'sort28_window'
sys.path.insert(0,str(base))
from probe import counterexample,fixed
from pysat.formula import IDPool
net=json.loads((base/'network.json').read_text())

def pack(n,gates):
    layers=[]
    ready=[0]*n
    for a,b in gates:
        depth=max(ready[a],ready[b])
        if depth==len(layers):layers.append([])
        layers[depth].append((a,b))
        ready[a]=ready[b]=depth+1
    return tuple(tuple(sorted(l)) for l in layers)

def reduced(pins):
    n=28-len(pins)
    ids=iter(range(n))
    wires=[pins[i] if i in pins else next(ids) for i in range(28)]
    gates=[]
    # virtual constants sort at extremes; variable identifiers follow the min/max outputs
    for lay in net:
        for i,j in lay:
            a,b=wires[i],wires[j]
            if 0<=a<n and 0<=b<n:
                gates.append(tuple(sorted((a,b))))
            wires[i],wires[j]=sorted((a,b))
    assert wires==sorted(wires)
    return pack(n,gates)

def prune(n,layers,seed):
    rng=random.Random(seed)
    width=256
    vals=[rng.getrandbits(width) for _ in range(n)]
    pool=IDPool(); nodes=[pool.id() for _ in range(n)]
    # map physical wire ids to implicit untangled static channels
    ids=list(range(n)); gates=[]; eliminated=[]
    with Solver(name='cadical195') as s:
        for level,layer in enumerate(layers):
            for a,b in layer:
                av,bv=vals[a],vals[b]; x,y=nodes[a],nodes[b]
                forward=not (av & ~bv) and not s.solve(assumptions=[x,-y])
                backward=not (bv & ~av) and not s.solve(assumptions=[y,-x])
                if forward:
                    eliminated.append([level,a,b,'ordered'])
                elif backward:
                    ids[a],ids[b]=ids[b],ids[a]
                    eliminated.append([level,a,b,'reversed'])
                else:
                    gates.append(tuple(sorted((ids[a],ids[b]))))
                    ids[a],ids[b]=sorted((ids[a],ids[b]))
                # Simulate semantic signals *on original physical wires* throughout.
                nodes=fixed(s,pool,nodes,[[(a,b)]])
                vals[a],vals[b]=av&bv,av|bv
    assert ids==sorted(ids)
    return pack(n,gates),eliminated

if __name__=='__main__':
    summary=[]
    for k in range(1,4):
        t=time.monotonic();n=28-k; distinct={}; levels=Counter(); rows=[]
        for pos in itertools.combinations(range(28),k):
            for constants in itertools.product([-1,28],repeat=k):
                pins=dict(zip(pos,constants)); layers=reduced(pins); key=(sum(map(len,layers)),len(layers))
                seq=tuple(pins.items())
                levels[key]+=1
                if layers not in distinct:distinct[layers]=(key,len(rows),seq)
                rows.append(dict(pins=seq,gates=key[0],depth=key[1]))
        candidates=sorted(distinct.items(),key=lambda x:x[1][:2])[:48]
        refined=[]
        for layers,(key,index,pins) in candidates:
            out,removed=prune(n,layers,20261204)
            assert counterexample(n,out) is None
            refined.append(dict(pins=pins,initial=key,final=[sum(map(len,out)),len(out)],removed=removed,net=out))
        best=min(refined,key=lambda x:x['final'])
        with gzip.open(here/f'reduction{n}.json.gz','wt') as f:json.dump(dict(census=rows,refined=refined),f)
        record=dict(n=n,total=len(rows),distinct=len(distinct),structural=min(levels),best=best['final'],pins=best['pins'],removed=best['removed'],seconds=time.monotonic()-t)
        print(record,flush=True)
        summary.append(record)
    (here/'reduction_summary.json').write_text(json.dumps(summary,indent=1))
