import itertools as it, collections as co,sys,json,time
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'quantum_routing_graphs_20261205'))
from run import graphs

def inspect(n,edges):
    start=time.monotonic();pairs=list(it.combinations(range(n),2));pid={p:i for i,p in enumerate(pairs)};E={tuple(sorted(e)) for e in edges}
    # analytic covered case, but exact checks still run through n6
    layouts=list(it.permutations(range(n))); idx={p:i for i,p in enumerate(layouts)}
    pos=np.argsort(layouts,axis=1)
    nbr=[]
    for p in layouts:
        a=[]
        for i,j in edges:
            q=list(p);q[i],q[j]=q[j],q[i];a.append(idx[tuple(q)])
        nbr.append(a)
    nbr=np.array(nbr)
    gp=np.full((n,n),n,dtype=np.int16);np.fill_diagonal(gp,0)
    for a,b in edges:gp[a,b]=gp[b,a]=1
    for k in range(n):gp=np.minimum(gp,gp[:,k,None]+gp[k,None,:])
    geom=np.array([gp[pos[:,a],pos[:,b]] for a,b in pairs])
    # layouts equivalent iff labeled adjacency masks agree. BFS from p and each
    # relevant neighbor, then minimum by orbit class.
    masks=((geom==1).T * (1<<np.arange(len(pairs),dtype=np.int64))).sum(1)
    cls,inv=np.unique(masks,return_inverse=True)
    N=len(layouts);D=np.full((1+len(edges),len(cls)),10000,dtype=np.int16)
    sources=[0]+list(nbr[0])
    for t,s in enumerate(sources):
        dist=np.full(N,10000,dtype=np.int16);dist[s]=0;todo=co.deque([s])
        while todo:
            x=todo.popleft()
            for y in nbr[x]:
                if dist[y]==10000:
                    dist[y]=dist[x]+1;todo.append(y)
        np.minimum.at(D[t],inv,dist)
    # fix p=identity by free relabeling of tokens; target classes span all layouts.
    for pi,g in enumerate(pairs):
        if geom[pi,0]==1:continue
        ready=(geom[pi,nbr[0]]<geom[pi,0])
        good=np.min(D[1:][ready],axis=0)==D[0]-1
        bad=np.flatnonzero(((cls>>pi)&1)!=0)
        bad=bad[~good[bad]]
        if len(bad):
            c=min(bad,key=lambda c:D[0,c]);dist=int(D[0,c])
            q=layouts[int(np.flatnonzero(inv==c)[0])]
            lock=[p for i,p in enumerate(pairs) if cls[c]>>i&1]
            seq=[g]+lock*(dist+1)
            return dict(n=n,edges=edges,status='counterexample',target=q,first=g,dist=dist,jit_first_distances=D[1:][ready,c].tolist(),seq=seq,classes=len(cls),seconds=time.monotonic()-start)
    return dict(n=n,edges=edges,status='proved',classes=len(cls),seconds=time.monotonic()-start)

if __name__=='__main__':
    for n in map(int,sys.argv[1:]):
        for edges in graphs(n):
            print(json.dumps(inspect(n,edges)),flush=True)
