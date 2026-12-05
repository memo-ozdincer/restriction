"""Independent closure using graph Lipschitz criterion instead of all-pairs metric."""
import itertools as it,json,time,sys
import numpy as np
from replay import solve
def closure(n,edges,cap):
    layouts=list(it.permutations(range(n))); ids={p:i for i,p in enumerate(layouts)}
    pairs=list(it.combinations(range(n),2)); L=len(layouts)
    pos=np.argsort(layouts,axis=1); nbr=[]
    for p in layouts:
        a=[]
        for i,j in edges:
            q=list(p);q[i],q[j]=q[j],q[i];a.append(ids[tuple(q)])
        nbr.append(a)
    nbr=np.array(nbr);gp=np.full((n,n),n,dtype=np.int16);np.fill_diagonal(gp,0)
    for i,j in edges:gp[i,j]=gp[j,i]=1
    for k in range(n):gp=np.minimum(gp,gp[:,k,None]+gp[k,None,:])
    geom=np.array([gp[pos[:,a],pos[:,b]] for a,b in pairs]);legal=geom[:,:,None]>geom[:,nbr]
    states=[np.zeros(L,dtype=np.int16)];seen={states[0].tobytes()};paths=[()];start=time.monotonic()
    for si,cost in enumerate(states):
        for pi,pair in enumerate(pairs):
            r=np.where(geom[pi]==1,cost,1000)
            for _ in range(int(gp.max())-1): r=np.minimum(r,np.where(legal[pi],r[nbr]+1,1000).min(1))
            # r is achievable by restricted routing. If r is 1-Lipschitz on
            # swaps and <= continuation on adjacent layouts, every unrestricted
            # prefix costs >= r: induction on route length.
            bad=np.where((r[:,None]>r[nbr]+1).any(1))[0]
            if len(bad):
                s=int(bad[0]);seq=(pair,)+paths[si];lay=layouts[s]
                a,b=[solve(n,edges,seq,lay,j) for j in (False,True)];assert a<b
                return dict(n=n,edges=edges,status='counterexample',states=len(states),sequence=seq,layout=lay,optimal=a,jit=b,seconds=time.monotonic()-start)
            v=(r-r.min()).astype(np.int16);key=v.tobytes()
            if key not in seen:
                if len(states)>=cap:return dict(n=n,edges=edges,status='cap',states=len(states),seconds=time.monotonic()-start)
                seen.add(key);states.append(v);paths.append((pair,)+paths[si])
    return dict(n=n,edges=edges,status='proved',states=len(states),seconds=time.monotonic()-start)
if __name__=='__main__':
    rows=list(map(json.loads,open('graphs.jsonl')))
    for r in rows:
        if r['status']=='cap': print(json.dumps(closure(r['n'],r['edges'],350000)),flush=True)
    n=6
    named={'cycle6':[(i,(i+1)%n) for i in range(n)],'star6':[(0,i) for i in range(1,n)],'K2,4':[(i,j) for i in range(2) for j in range(2,n)],'K3,3':[(i,j) for i in range(3) for j in range(3,n)],'K6-e':[p for p in it.combinations(range(n),2) if p!=(0,1)],'2x3_grid':[(0,1),(1,2),(3,4),(4,5),(0,3),(1,4),(2,5)]}
    for name,edges in named.items():print(json.dumps(dict(name=name,**closure(n,edges,10000))),flush=True)
