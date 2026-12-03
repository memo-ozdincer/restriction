from discrepancy import *
def main():
 t=time.time();out={};fresh=np.load(P/'fresh_roots.npy',allow_pickle=False);perms=list(itertools.permutations(range(N)));order=np.random.default_rng(3004125).permutation(480)[:50];views=[fresh,np.array([inverse(s) for s in fresh],np.uint32),np.array([transpose(s) for s in fresh],np.uint32),np.array([transpose(inverse(s)) for s in fresh],np.uint32)]
 roots=np.stack([conjugate(views[i//120],perms[i%120]) for i in order],axis=1).ravel();assert np.all(a.dist[roots]==a.dist[np.repeat(fresh,len(order))])
 for mode in ('inf','mix'):
  w,meta=a.b.read_checkpoint(a.R/f'trained_models/Card_5/identity-{mode}/alphacnot_5ALL_id.pkl',5);L,S,c,u=solve(w['pi'],roots,np.empty((len(roots),0),int));r=[]
  for j,s in enumerate(fresh):
   rows=[]
   for k,i in enumerate(order):
    q=j*len(order)+k;length=int(L[q])
    if length>=99:rows.append(dict(orientation=int(i),length=99,actions=[]));continue
    p=perms[i%120];v=i//120;seq=[a.ACT.index((p[x],p[y])) for x,y in (a.ACT[b] for b in S[q,:length])]
    if v&2:seq=[a.ACT.index((a.ACT[b][1],a.ACT[b][0])) for b in seq[::-1]]
    if v&1:seq=seq[::-1]
    a.verify(s,seq);rows.append(dict(orientation=int(i),length=length,actions=seq))
   r.append(rows)
  C=L.reshape(100,-1);out[mode]=dict(optimal20=int((C[:,:20].min(1)==a.dist[fresh]).sum()),optimal50=int((C.min(1)==a.dist[fresh]).sum()),logical_calls=c,unique_calls=u,rows=r);print(mode,out[mode]['optimal20'],out[mode]['optimal50'],flush=True)
 (P/'orbit_fresh.json').write_text(json.dumps(dict(order=order.tolist(),result=out,wall=time.time()-t),indent=2))
if __name__=='__main__':main()
