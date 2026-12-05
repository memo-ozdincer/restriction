import itertools as it,numpy as np,json,sys
from functools import lru_cache
def features(p):
    o=[0]*6
    for a,b,c in it.combinations(p,3):
        if a<b:
            j=0 if b<c else 1 if a<c else 3
        else:
            j=2 if a<c else 4 if b<c else 5
        o[j]+=1
    K=sum(a>b for i,a in enumerate(p) for b in p[i+1:])
    return [K,*o[1:]]
def local_rows(n):
    ps=list(it.permutations(range(n)));fts={p:np.array(features(p),np.int16) for p in ps}
    for p in ps:
        for a in range(n-1):
            l,r=sorted((p.index(a),p.index(a+1)));g=r-l-1
            if g==0:continue
            z=p[l+1:r]
            f=np.array([fts[p]-fts[p[:l]+z[:k]+(p[l],p[r])+z[k:]+p[r+1:]] for k in range(g+1)])
            yield p,a,g,f
def run():
    # Coefficients on K,132,213,231,312,321; integer nonnegative.
    weights=np.array([(a,*cs) for a in range(1,8) for cs in it.product(range(4),repeat=5)],dtype=np.int16)
    for n in range(3,8):
        count=0
        for p,a,g,f in local_rows(n):
            count+=1
            keep=(f@weights.T).max(0)>=g
            weights=weights[keep]
            if not len(weights):
                print(json.dumps(dict(n=n,count=count,weights=0,p=p,a=a,g=g,delta=f.tolist())),flush=True);return
        print(json.dumps(dict(n=n,count=count,weights=len(weights),examples=weights[:20].tolist())),flush=True)
if __name__=='__main__':run()
