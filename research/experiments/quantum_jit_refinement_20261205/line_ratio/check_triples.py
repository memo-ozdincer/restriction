import itertools as it,numpy as np,json
def run(n):
    ps=list(it.permutations(range(n)));idx={p:i for i,p in enumerate(ps)}
    F={p:2*sum(not(a<b<c or a>b>c) for a,b,c in it.combinations(p,3)) for p in ps}
    gates=0;maxswap=0
    for p in ps:
        for a in range(n-1):
            q=tuple(a+1 if x==a else a if x==a+1 else x for x in p)
            inc=F[q]-F[p];assert inc<=2*(n-2)
            maxswap=max(maxswap,inc)
            l,r=sorted((p.index(a),p.index(a+1)));g=r-l-1
            if not g:continue
            z=p[l+1:r]
            q=p[:l]+z+(p[l],p[r])+p[r+1:]
            q2=p[:l]+(p[l],p[r])+z+p[r+1:]
            decrease1=F[p]-F[q];decrease2=F[p]-F[q2]
            assert decrease1+decrease2==2*g,(p,a,decrease1,decrease2)
            gates+=1
    print(json.dumps(dict(n=n,layouts=len(ps),positive_gap_cases=gates,reference_increase=maxswap)),flush=True)
for n in range(3,9):run(n)
