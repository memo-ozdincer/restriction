import itertools as it,numpy as np,time,json,sys,gzip
def run(n):
    t=time.monotonic();ps=list(it.permutations(range(n)));idx={p:i for i,p in enumerate(ps)};N=len(ps)
    dst=np.zeros((N,n-1,n-1),dtype=np.int32)
    valid=np.zeros((N,n-1,n-1),dtype=bool);cost=np.zeros((N,n-1),dtype=np.int16)
    ref=np.zeros((N,n-1),dtype=np.int32)
    un=np.zeros((N,2),dtype=np.int32);uc=np.zeros((N,2),dtype=np.int16)
    for j,p in enumerate(ps):
        l=p.index(0);r=p.index(n-1)
        uc[j]=[l,n-1-r]
        un[j]=[idx[(0,)+p[:l]+p[l+1:]],idx[p[:r]+p[r+1:]+(n-1,)]]
        for a in range(n-1):
            l,r=sorted((p.index(a),p.index(a+1)));g=r-l-1;cost[j,a]=g
            z=p[l+1:r]
            for k in range(g+1):
                q=p[:l]+z[:k]+(p[l],p[r])+z[k:]+p[r+1:]
                dst[j,a,k]=idx[q];valid[j,a,k]=True
            q=tuple(a+1 if x==a else a if x==a+1 else x for x in p);ref[j,a]=idx[q]
    for C in range(1,n+3):
        v=np.zeros(N,dtype=np.int32);epochs=0;status=None
        while True:
            z=np.where(valid,v[dst],100000).min(2)+cost
            z=np.where(cost>0,z,0)
            w=np.maximum(np.maximum(z.max(1),(v[un]+uc).max(1)),np.maximum(0,v[ref].max(1)-C))
            epochs+=1
            assert np.all(w>=v)
            if w[0]>0:status='refuted-adaptive';break
            if np.array_equal(w,v):status='proved-width';break
            v=w
            if epochs>=3000:status='cap';break
        print(json.dumps(dict(n=n,C=C,epochs=epochs,max_value=int(w.max()),value_identity=int(w[0]),status=status,seconds=time.monotonic()-t)),flush=True)
        if status=='proved-width':
            with gzip.open(f'anchored_certificate{n}.txt.gz','wt') as file:
                file.write(f'{n} {C} {N}\n');file.write(' '.join(map(str,w.tolist()))+'\n')
            break
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):run(n)
