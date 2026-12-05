import itertools as it,numpy as np,time,json,sys
def run(n):
    t=time.monotonic();ps=list(it.permutations(range(n)));idx={p:i for i,p in enumerate(ps)};N=len(ps)
    dst=np.zeros((N,n-1,n-1),dtype=np.int32)
    valid=np.zeros((N,n-1,n-1),dtype=bool);cost=np.zeros((N,n-1),dtype=np.int16)
    nbr=np.zeros((N,n-1),dtype=np.int32)
    for j,p in enumerate(ps):
        for a in range(n-1):
            l,r=sorted((p.index(a),p.index(a+1)));g=r-l-1;cost[j,a]=g
            z=p[l+1:r]
            for k in range(g+1):
                q=p[:l]+z[:k]+(p[l],p[r])+z[k:]+p[r+1:]
                dst[j,a,k]=idx[q];valid[j,a,k]=True
            q=p[:a]+(p[a+1],p[a])+p[a+2:];nbr[j,a]=idx[q]
    v=np.zeros(N,dtype=np.int32);epochs=0
    while True:
        # inactive gates self-loop at cost 0, but max cannot exceed final
        # value from active edges; ignore to ensure terminal states exact.
        z=np.where(valid,v[dst],100000).min(2)+cost
        z=np.where(cost>0,z,0)
        w=z.max(1);epochs+=1
        assert np.all(w>=v)
        if np.array_equal(w,v):break
        v=w
        assert epochs<5000
    opt=np.array([min(sum(a>b for i,a in enumerate(p) for b in p[i+1:]),sum(a<b for i,a in enumerate(p) for b in p[i+1:])) for p in ps])
    ratios=v/np.maximum(1,opt);i=int(ratios.argmax())
    lips=np.abs(v[:,None]-v[nbr]);ii,jj=np.unravel_index(lips.argmax(),lips.shape)
    print(json.dumps(dict(n=n,epochs=epochs,max_value=int(v.max()),max_ratio=float(ratios[i]),ratio_p=ps[i],ratio_v=int(v[i]),ratio_kend=int(opt[i]),lipschitz=int(lips[ii,jj]),lip_p=ps[ii],lip_q=ps[nbr[ii,jj]],lip_values=[int(v[ii]),int(v[nbr[ii,jj]])],seconds=time.monotonic()-t)),flush=True)
    np.savez_compressed('adaptive%d.npz'%n,p=np.array(ps,dtype=np.uint8),v=v)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):run(n)
