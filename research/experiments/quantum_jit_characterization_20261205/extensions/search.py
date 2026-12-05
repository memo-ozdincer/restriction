import numpy as np, itertools as it, json, math, time, sys
from collections import defaultdict

def setup(n):
    layouts=list(it.permutations(range(n))); idx={p:i for i,p in enumerate(layouts)}
    adj=np.array([[idx[p[:i]+(p[i+1],p[i])+p[i+2:]] for i in range(n-1)] for p in layouts])
    pos=np.argsort(layouts,axis=1)
    pairs=list(it.combinations(range(n),2))
    dist=np.abs(pos[:,[a for a,b in pairs]].T-pos[:,[b for a,b in pairs]].T)
    legal=(dist[:,adj]<dist[:,:,None])
    return layouts,adj,pairs,dist,legal

def prepend(x, pi, adj, dist, legal, jit):
    y=np.where(dist[pi]==1,x,20000)
    if jit:
        for _ in range(dist.shape[0]): # at most n-2 needed
            z=np.minimum(y,np.where(legal[pi],y[adj]+1,20000).min(axis=1))
            if np.array_equal(y,z):break
            y=z
    else:
        while True:
            z=np.minimum(y,(y[adj]+1).min(axis=1))
            if np.array_equal(y,z):break
            y=z
    return y.astype(np.int16)

def beam(n,K,depth):
    layouts,adj,pairs,dist,legal=setup(n)
    v=np.zeros(len(layouts),dtype=np.int16)
    pool=[(v,v,())];best=1;record=None
    for d in range(1,depth+1):
        candidates={}
        for j,u,s in pool:
            for pi,p in enumerate(pairs):
                jj=prepend(j,pi,adj,dist,legal,True)
                uu=prepend(u,pi,adj,dist,legal,False)
                ratios=jj/np.maximum(1,uu)
                ix=int(ratios.argmax());r=float(ratios[ix])
                if r>best:
                    best=r;record=dict(n=n,depth=d,seq=[p]+list(s),layout=layouts[ix],opt=int(uu[ix]),jit=int(jj[ix]),ratio=r)
                    print(json.dumps(record),flush=True)
                # diversity by actual cost profile; keep low opt / high gap plus potential
                score=(r,float((jj-uu).max()),float(np.mean(jj-uu)))
                key=(jj.tobytes(),uu.tobytes())
                if key not in candidates:candidates[key]=(score,jj,uu,(p,)+s)
        pool=[(j,u,s) for score,j,u,s in sorted(candidates.values(),key=lambda q:q[0],reverse=True)[:K]]
    return record
if __name__=='__main__':
    for n,K,d in [(5,80,24),(6,40,18),(7,12,10)]:
        beam(n,K,d)
