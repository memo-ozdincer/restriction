import itertools as it,collections as co,json,sys,time
def explore(n,C,D,S,anchored,cap=300000):
    ps=list(it.permutations(range(n)));idx={p:i for i,p in enumerate(ps)};N=len(ps)
    ref=[[idx[tuple(a+1 if x==a else a if x==a+1 else x for x in p)] for a in range(n-1)] for p in ps]
    gate=[]
    for p in ps:
        gs=[]
        for a in range(n-1):
            l,r=sorted((p.index(a),p.index(a+1)));g=r-l-1;z=p[l+1:r]
            gs.append((g,[idx[p[:l]+z[:k]+(p[l],p[r])+z[k:]+p[r+1:]] for k in range(g+1)]))
        if anchored:
            l=p.index(0);r=p.index(n-1)
            gs.extend([(l,[idx[(0,)+p[:l]+p[l+1:]]]),(n-1-r,[idx[p[:r]+p[r+1:]+(n-1,)]] )])
        gate.append(gs)
    start=(0,((0,0),));q=co.deque([start]);seen={start:(None,None)};t=time.monotonic()
    def witness(z,action):
        seq=[action]
        while seen[z][0] is not None:
            z,a=seen[z];seq.append(a)
        return list(reversed(seq))
    while q:
        node=q.popleft();slack,s=node
        for a in range(n-1+2*anchored):
            out={}
            for p,c in s:
                g,ends=gate[p][a];c+=g
                for v in ends:out[v]=min(out.get(v,100000),c)
            inc=min(out.values());z=(slack-inc,tuple(sorted((p,c-inc) for p,c in out.items() if c<=inc+D)))
            if z[0]<0:return dict(status='failed-certificate',n=n,C=C,D=D,S=S,anchored=anchored,seen=len(seen),trace=witness(node,a),seconds=time.monotonic()-t)
            if z not in seen:seen[z]=(node,a);q.append(z)
        for a in range(n-1):
            z=(min(S,slack+C),tuple(sorted((ref[p][a],c) for p,c in s)))
            if z not in seen:seen[z]=(node,128+a);q.append(z)
        if len(seen)>cap:return dict(status='cap',n=n,C=C,D=D,S=S,anchored=anchored,seen=len(seen),seconds=time.monotonic()-t)
    return dict(status='closed',n=n,C=C,D=D,S=S,anchored=anchored,seen=len(seen),seconds=time.monotonic()-t)
if __name__=='__main__':
    for n,anchored in [(4,True),(6,False)]:
      for D,S in [(0,2),(2,4),(2,8),(4,8),(4,16),(6,16),(8,24)]:
        r=explore(n,2,D,S,anchored);print(json.dumps(r),flush=True)
        if r['status']=='closed':break
