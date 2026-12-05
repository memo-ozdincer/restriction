import itertools as it, collections as co, json, sys, time
import numpy as np
def graph(n,edges,cap=30000):
    layouts=list(it.permutations(range(n))); ids={p:i for i,p in enumerate(layouts)}
    pairs=list(it.combinations(range(n),2)); L=len(layouts)
    pos=np.argsort(layouts,axis=1); nbr=[]
    for p in layouts:
        a=[]
        for i,j in edges:
            q=list(p);q[i],q[j]=q[j],q[i];a.append(ids[tuple(q)])
        nbr.append(a)
    nbr=np.array(nbr)
    gp=np.full((n,n),n,dtype=np.int16);np.fill_diagonal(gp,0)
    for i,j in edges:gp[i,j]=gp[j,i]=1
    for k in range(n):gp=np.minimum(gp,gp[:,k,None]+gp[k,None,:])
    D=np.full((L,L),1000,dtype=np.int16);np.fill_diagonal(D,0)
    for i in range(L):D[i,nbr[i]]=1
    for k in range(L):D=np.minimum(D,D[:,k,None]+D[k,None,:])
    geom=np.array([gp[pos[:,a],pos[:,b]] for a,b in pairs])
    legal=geom[:,:,None]>geom[:,nbr]
    states=[np.zeros(L,dtype=np.int16)];seen={states[0].tobytes()};paths=[()];start=time.monotonic()
    for si,cost in enumerate(states):
        for pi,pair in enumerate(pairs):
            base=np.where(geom[pi]==1,cost,1000)
            restricted=base.copy()
            for _ in range(n-1):restricted=np.minimum(restricted,np.where(legal[pi],restricted[nbr]+1,1000).min(1))
            # unrestricted via exact metric from all layouts
            exact=(D+base[None,:]).min(1)
            if not np.array_equal(exact,restricted):
                s=int(np.argmax(restricted-exact));seq=(pair,)+paths[si]
                return dict(n=n,edges=edges,status='counterexample',states=len(states),sequence=seq,layout=layouts[s],optimal=int(exact[s]),jit=int(restricted[s]),seconds=time.monotonic()-start)
            v=(exact-exact.min()).astype(np.int16);key=v.tobytes()
            if key not in seen:
                if len(states)>=cap:return dict(n=n,edges=edges,status='cap',states=len(states),seconds=time.monotonic()-start)
                seen.add(key);states.append(v);paths.append((pair,)+paths[si])
    return dict(n=n,edges=edges,status='proved',states=len(states),seconds=time.monotonic()-start)
def graphs(n):
    pairs=list(it.combinations(range(n),2));perms=list(it.permutations(range(n)));pidx={p:i for i,p in enumerate(pairs)};seen=set()
    for mask in range(1<<len(pairs)):
        if mask in seen:continue
        edges=[p for i,p in enumerate(pairs) if mask>>i&1]
        reached={0}
        for _ in range(n):
            for a,b in edges:
                if a in reached or b in reached:reached.update((a,b))
        if len(reached)!=n:continue
        for p in perms:seen.add(sum(1<<pidx[tuple(sorted((p[a],p[b])))] for a,b in edges))
        yield edges
def main():
    for n in map(int,sys.argv[1:]):
        for edges in graphs(n):print(json.dumps(graph(n,edges)),flush=True)
if __name__=='__main__':main()
