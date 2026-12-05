import itertools as it,json
def check(n):
    B=n*n;count=0;min_slack=None;max_increase=0
    def phi(p,q):
        rank={x:i for i,x in enumerate(q)}
        return sum(B-min(rank[a],rank[b]) for i,a in enumerate(p) for b in p[i+1:] if rank[a]>rank[b])
    q=tuple(range(n))
    swaps=[q[:i]+(q[i+1],q[i])+q[i+2:] for i in range(n-1)]
    for p in it.permutations(q):
        a=phi(p,q)
        for r in swaps:
            inc=phi(p,r)-a
            assert inc<=B+2*(n-2)
            max_increase=max(max_increase,inc)
        for i in range(n-1):
            l,r=sorted((p.index(i),p.index(i+1)));g=r-l-1
            if g==0:continue
            interior=p[l+1:r];L=sum(x<i for x in interior);H=g-L
            v=p[:l]+interior+(p[l],p[r])+p[r+1:] if L>=H else p[:l]+(p[l],p[r])+interior+p[r+1:]
            dec=a-phi(v,q)
            assert 2*dec>=g,(n,p,i,dec)
            slack=2*dec-g
            min_slack=slack if min_slack is None else min(min_slack,slack)
            count+=1
    return dict(n=n,gate_layouts=count,min_twice_decrease_slack=min_slack,max_opt_swap_increase=max_increase)
if __name__=='__main__':
    for n in range(2,8):print(json.dumps(check(n)),flush=True)
