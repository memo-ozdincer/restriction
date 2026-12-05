import itertools as it, numpy as np,json,sys
def check(n):
    ps=list(it.permutations(range(n)));idx={p:i for i,p in enumerate(ps)};N=len(ps)
    P=np.array(ps);pos=np.argsort(P,axis=1)
    K=sum((P[:,i]>P[:,j]).astype(np.int32) for i in range(n) for j in range(i+1,n))
    F=np.abs(pos-np.arange(n)).sum(1)
    G=np.abs(np.diff(pos,axis=1)).sum(1)-(n-1)
    G2=(np.abs(np.diff(pos,axis=1))>1).sum(1)
    TV=np.abs(np.diff(P,axis=1)).sum(1)-(n-1)
    def loop():
        for i,p in enumerate(ps):
            for a in range(n-1):
                l,r=sorted((p.index(a),p.index(a+1)));g=r-l-1
                if not g:continue
                z=p[l+1:r]
                dest=[idx[p[:l]+z[:k]+(p[l],p[r])+z[k:]+p[r+1:]] for k in range(g+1)]
                yield i,a,g,dest
    features=np.stack([K,F,G,G2,TV],1)
    combos=[]
    # exact nonnegative integral linear combinations, coefficients 0..3; reject zero.
    for c in it.product(range(4),repeat=5):
        if not any(c) or sum(c)>6:continue
        combos.append(c)
    co=np.array(combos);v=features@co.T
    active=np.arange(len(combos));witness={}
    for i,a,g,dest in loop():
        diff=v[i,active]-v[dest][:,active].min(0)
        bad=diff<g
        for k in active[bad]:witness[int(k)]=(ps[i],a,g,int(v[i,k]-v[dest,k].min()))
        active=active[~bad]
        if not len(active):break
    # actual Lipschitz maximum for candidates that survive
    out=[]
    for k in active:
        L=0
        for i,p in enumerate(ps):
            for a in range(n-1):
                j=idx[tuple(a+1 if x==a else a if x==a+1 else x for x in p)]
                L=max(L,abs(int(v[i,k]-v[j,k])))
        out.append(dict(coeff=combos[k],L=L))
    return dict(n=n,features=['Kendall','footrule','target_gap','target_broken','physical_rankTV'],total=len(combos),survivors=out,failures=[dict(coeff=combos[k],witness=w) for k,w in witness.items()])
if __name__=='__main__':
 for n in map(int,sys.argv[1:]):
    r=check(n);print(json.dumps(r),flush=True)
