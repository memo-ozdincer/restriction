import itertools as it,collections as co,json,sys,time
def explore(n,K,cap=500000):
    ps=list(it.permutations(range(n)));idx={p:i for i,p in enumerate(ps)};N=len(ps)
    ref=[[idx[tuple(a+1 if x==a else a if x==a+1 else x for x in p)] for a in range(n-1)] for p in ps]
    gate=[]
    for p in ps:
        gs=[]
        for a in range(n-1):
            l,r=sorted((p.index(a),p.index(a+1)));g=r-l-1;z=p[l+1:r]
            gs.append((g,[idx[p[:l]+z[:k]+(p[l],p[r])+z[k:]+p[r+1:]] for k in range(g+1)]))
        l=p.index(0);r=p.index(n-1)
        gs.extend([(l,[idx[(0,)+p[:l]+p[l+1:]]]),(n-1-r,[idx[p[:r]+p[r+1:]+(n-1,)]] )])
        gate.append(gs)
    start=(0,((0,0),));q=co.deque([start]);seen={start:(None,None)};t=time.monotonic()
    depth=0
    def witness(z,action):
        seq=[action]
        while seen[z][0] is not None:
            z,a=seen[z];seq.append(a)
        return list(reversed(seq))
    while q:
        node=q.popleft();m,s=node
        for a in range(n+1):
            out={}
            for p,c in s:
                g,ends=gate[p][a];c+=g
                if c>2*K:continue
                for v in ends:
                    out[v]=min(out.get(v,2*K+1),c)
            z=(m,tuple(sorted(out.items())))
            if not out or min(out.values())>2*m:
                return dict(status='witness',n=n,K=K,seen=len(seen),m=m,trace=witness(node,a),seconds=time.monotonic()-t)
            if z not in seen:seen[z]=(node,a);q.append(z)
        if m<K:
            for a in range(n-1):
                z=(m+1,tuple(sorted((ref[p][a],c) for p,c in s)))
                if z not in seen:seen[z]=(node,128+a);q.append(z)
        if len(seen)>cap:return dict(status='cap',n=n,K=K,seen=len(seen),seconds=time.monotonic()-t)
    return dict(status='closed',n=n,K=K,seen=len(seen),seconds=time.monotonic()-t)
if __name__=='__main__':
    for K in range(3,7):
        r=explore(4,K);print(json.dumps(r),flush=True)
        if r['status']=='witness':break
