import itertools as it,collections as co,json,sys,time
def explore(n,C,D,S,anchored,cap=100000):
    ps=list(it.permutations(range(n)));idx={p:i for i,p in enumerate(ps)};N=len(ps);INF=D+1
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
    # Sparse finite values only; a profile A worse than B if support A subset B and each cost >= B cost.
    start=((0,0),);q=co.deque([start]);byk={1:{start}};live={start};seen={start:(None,None)};t=time.monotonic()
    def witness(z,action):
        seq=[action]
        while seen[z][0] is not None:z,a=seen[z];seq.append(a)
        return list(reversed(seq))
    nadd=1;nremove=0;checked=0
    def add(z,parent,a):
        nonlocal nadd,nremove
        if z in seen:return
        checked_dict=dict(z);k=len(z)
        for s,group in byk.items():
            if s<=k:
                for v in group:
                    if all(p in checked_dict and c>=checked_dict[p] for p,c in v):return
        toremove=[]
        for s,group in byk.items():
            if s>=k:
                for v in group:
                    vd=dict(v)
                    if all(p in vd and c>=vd[p] for p,c in z):toremove.append(v)
        for v in toremove:
            byk[len(v)].remove(v);live.remove(v);nremove+=1
        byk.setdefault(k,set()).add(z);live.add(z);seen[z]=(parent,a);q.append(z);nadd+=1
    while q:
        node=q.popleft()
        if node not in live:continue
        checked+=1
        for a in range(n-1+2*anchored):
            out={}
            for p,c in node:
                g,ends=gate[p][a];c+=g
                if c>D:continue
                for v in ends:out[v]=min(out.get(v,INF),c)
            z=tuple(sorted(out.items()))
            if not out or min(out.values())>0:return dict(status='failed-certificate',n=n,C=C,D=D,S=S,anchored=anchored,nadd=nadd,live=len(live),checked=checked,trace=witness(node,a),seconds=time.monotonic()-t)
            add(z,node,a)
        for a in range(n-1):
            z=tuple(sorted((ref[p][a],max(-S,c-C)) for p,c in node));add(z,node,128+a)
        if nadd>cap:return dict(status='cap',n=n,C=C,D=D,S=S,anchored=anchored,nadd=nadd,live=len(live),checked=checked,seconds=time.monotonic()-t)
    # export full inductive set for independent validator if closed.
    return dict(status='closed',n=n,C=C,D=D,S=S,anchored=anchored,nadd=nadd,nremove=nremove,live=len(live),checked=checked,seconds=time.monotonic()-t,profiles=[list(x) for x in sorted(live)])
if __name__=='__main__':
    n=int(sys.argv[1]);anchored=int(sys.argv[2])
    for D,S in [(0,4),(2,8),(4,16),(6,24),(8,32)]:
      r=explore(n,2,D,S,anchored);print(json.dumps(r),flush=True)
      if r['status']=='closed':break
