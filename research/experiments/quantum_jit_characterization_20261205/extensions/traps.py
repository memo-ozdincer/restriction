import sys,itertools as it,numpy as np,json,random,time
from pathlib import Path
base=Path(__file__).resolve().parents[2]/'quantum_routing_graphs_20261205'
sys.path.insert(0,str(base))
from run import graphs

def inspect(n,edges,num=10):
    layouts=list(it.permutations(range(n))); idx={p:i for i,p in enumerate(layouts)}
    pos=np.argsort(layouts,axis=1)
    nbr=np.array([[idx[tuple(list(p[:a])+[p[b]]+list(p[a+1:b])+[p[a]]+list(p[b+1:]))] for a,b in edges] for p in layouts])
    # edges generated canonically increasing endpoints
    g=np.full((n,n),n,dtype=np.int8);np.fill_diagonal(g,0)
    for a,b in edges:g[a,b]=g[b,a]=1
    for x in range(n):g=np.minimum(g,g[:,x,None]+g[x,None,:])
    d=np.array([g[pos[:,a],pos[:,b]] for a,b in edges]);legal=d[:,:,None]>d[:,nbr]
    stable=(d==1).all(0)
    rng=random.Random(20261205);orders=[tuple(range(len(edges))),tuple(reversed(range(len(edges))))]
    for _ in range(num-2):
        x=list(range(len(edges)));rng.shuffle(x);orders.append(tuple(x))
    for order in dict.fromkeys(orders):
        can=stable.copy();rounds=0
        while True:
            old=can.copy()
            for pi in reversed(order):
                x=(d[pi]==1)&can
                for _ in range(n-2):x|=(legal[pi]&x[nbr]).any(1)
                can=x
            rounds+=1
            assert np.all(~old|can)
            if np.array_equal(can,old):break
        if not can.all():
            bad=int(np.flatnonzero(~can)[0])
            return dict(n=n,edges=edges,order=[edges[i] for i in order],stable=int(stable.sum()),unreachable=int((~can).sum()),layout=layouts[bad],rounds=rounds,status='trap')
    return dict(n=n,edges=edges,status='all_reachable',orders=len(set(orders)),stable=int(stable.sum()))
if __name__=='__main__':
    for n in range(2,7):
        for edges in graphs(n):
            print(json.dumps(inspect(n,edges)),flush=True)
