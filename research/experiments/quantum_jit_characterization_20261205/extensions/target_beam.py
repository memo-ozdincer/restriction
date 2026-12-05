import itertools as it, numpy as np,json
from search import setup,prepend
def run(n,K,depth):
    layouts,adj,pairs,dist,legal=setup(n)
    kend=np.array([sum(a>b for i,a in enumerate(p) for b in p[i+1:]) for p in layouts])
    kd=np.maximum(1,np.minimum(kend,n*(n-1)//2-kend))
    target=[pairs.index((i,i+1)) for i in range(n-1)]
    zero=np.zeros(len(layouts),dtype=np.int16);pool=[(zero,())];best=1.;record=None
    for d in range(1,depth+1):
        candidates={}
        for j,s in pool:
            for pi in target:
                jj=prepend(j,pi,adj,dist,legal,True)
                ratios=jj/kd;ix=int(ratios.argmax());r=float(ratios[ix])
                if r>best:
                    best=r;record=dict(n=n,depth=d,seq=[pairs[pi]]+list(s),layout=layouts[ix],kendall_upper=int(kd[ix]),jit=int(jj[ix]),ratio_lower=r)
                    print(json.dumps(record),flush=True)
                score=(r,float((jj/kd).mean()),float(jj.max()))
                key=jj.tobytes()
                if key not in candidates:candidates[key]=(score,jj,(pairs[pi],)+s)
        pool=[(j,s) for score,j,s in sorted(candidates.values(),key=lambda q:q[0],reverse=True)[:K]]
    print(json.dumps(dict(n=n,done=True,best=best)),flush=True)
if __name__=='__main__':
    for n,K,d in [(5,80,60),(6,60,60),(7,30,50)]:run(n,K,d)
