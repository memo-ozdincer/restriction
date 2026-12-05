"""Exact finite characterization via target automorphism orbit distances."""
import itertools as it,json,collections,time,sys
import numpy as np

def check(n,edges,all_bad=False):
    start=time.monotonic()
    edges=[tuple(e) for e in edges]
    eset=set(tuple(sorted(e)) for e in edges)
    layouts=list(it.permutations(range(n)))
    ids={p:i for i,p in enumerate(layouts)}
    pos=np.argsort(layouts,axis=1)
    gp=np.full((n,n),n,dtype=np.int16);np.fill_diagonal(gp,0)
    for a,b in edges:gp[a,b]=gp[b,a]=1
    for k in range(n):gp=np.minimum(gp,gp[:,k,None]+gp[k,None,:])
    nbr=[]
    for p in layouts:
        row=[]
        for a,b in edges:
            q=list(p);q[a],q[b]=q[b],q[a];row.append(ids[tuple(q)])
        nbr.append(row)
    nbr=np.array(nbr)
    aut=np.where(np.all(np.array([gp[pos[:,a],pos[:,b]]==1 for a,b in edges]),axis=0))[0]
    d=np.full(len(layouts),-1,dtype=np.int16);d[aut]=0
    dq=collections.deque(aut)
    while dq:
        x=dq.popleft()
        for y in nbr[x]:
            if d[y]<0:d[y]=1+d[x];dq.append(y)
    assert np.all(d>=0)
    improves=d[:,None]>d[nbr]
    bad=[]
    for a,b in edges:
        geom=gp[pos[:,a],pos[:,b]]
        fails=np.where((geom>1)& ~np.any(improves&(geom[:,None]>geom[nbr]),axis=1))[0]
        for x in fails:
            bad.append(dict(layout=list(layouts[x]),gate=[a,b],distance=int(d[x])))
            if not all_bad:break
        if bad and not all_bad:break
    return dict(n=n,edges=edges,status='counterexample' if bad else 'proved',orbit_size=len(aut),states=len(layouts),bad=min(bad,key=lambda b:b['distance']) if bad else None,bad_count=len(bad) if all_bad else None,seconds=time.monotonic()-start)

if __name__=='__main__':
    src=sys.argv[1] if len(sys.argv)>1 else '../../quantum_routing_graphs_20261205/six.jsonl'
    for i,row in enumerate(map(json.loads,open(src))):
        print(json.dumps(dict(index=i,**check(row['n'],row['edges'],True))),flush=True)
