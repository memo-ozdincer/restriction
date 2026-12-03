from audit import *
import itertools
def solve(w,roots,prefix):
 cur=roots.copy();hist=np.full((len(roots),17),-1,np.int64);hist[:,0]=cur;seq=np.full((len(roots),16),-1,np.int8);active=np.ones(len(cur),bool);cache={};count=0;unique=0
 for t in range(16):
  idx=np.flatnonzero(active)
  if not len(idx):break
  s=cur[idx]
  if t<prefix.shape[1]:a0=prefix[idx,t]
  else:
   count+=len(s);new=np.array([v for v in np.unique(s) if int(v) not in cache],dtype=np.uint32);unique+=len(new)
   if len(new):
    for v,z in zip(new,a.forward(w,new).argmax(1)):cache[int(v)]=int(z)
   a0=np.array([cache[int(v)] for v in s],int)
  ns=a.moves(s)[np.arange(len(s)),a0];seq[idx,t]=a0;cur[idx]=ns;hist[idx,t+1]=ns;active[idx]=ns!=ROOT;active[idx[(hist[idx,:t+1]==ns[:,None]).any(1)]]=False
 L=(seq>=0).sum(1);ok=cur==ROOT
 for i in np.flatnonzero(ok):a.verify(roots[i],list(map(int,seq[i,:L[i]])))
 return np.where(ok,L,99),seq,count,unique
def conjugate(x,perm):
 # m'_{ij} = m_{perm[i],perm[j]}; transformed CNOT i->j maps to perm[i]->perm[j].
 x=np.asarray(x,dtype=np.uint32);y=np.zeros_like(x)
 for i in range(N):
  for j in range(N):y|=((x>>int(N*perm[i]+perm[j]))&1)<<(N*i+j)
 return y
def run():
 t=time.time();gold=a.U[:100];out=[]
 for mode in ('inf','mix'):
  w,meta=a.b.read_checkpoint(a.R/f'trained_models/Card_5/identity-{mode}/alphacnot_5ALL_id.pkl',5);w=w['pi']
  for k in [1,2]:
   pref=np.array(list(itertools.product(range(G),repeat=k)),int);n=len(pref);orig=np.repeat(gold,n);costs,paths,count,unique=solve(w,orig,np.tile(pref,(100,1)));C=costs.reshape(100,n);bs=C.min(1);rows=[]
   for j,g in enumerate(gold):
    at=j*n+int(C[j].argmin()); rows.append(dict(gold=j,best=int(bs[j]),best_actions=paths[at,:int((paths[at]>=0).sum())].tolist(),optimal_candidates=int((C[j]==a.dist[g]).sum()),costs=C[j].tolist()))
   r=dict(mode=mode,arm=f'prefix{k}',n=n,logical_calls=count,unique_calls=unique,noptimal=int((bs==a.dist[gold]).sum()),rows=rows);out.append(r);print({k:v for k,v in r.items() if k!='rows'},flush=True)
  perms=np.array(list(itertools.permutations(range(N))));rng=np.random.default_rng(712903);idx=rng.permutation(len(perms));perms=perms[idx]
  orig=np.repeat(gold,len(perms));roots=np.stack([conjugate(gold,p) for p in perms],axis=1).ravel();assert np.array_equal(a.dist[orig],a.dist[roots])
  costs,paths,count,unique=solve(w,roots,np.empty((len(roots),0),int));C=costs.reshape(100,len(perms));inverse=np.array([[a.ACT.index((int(p[i]),int(p[j]))) for i,j in a.ACT] for p in perms],int)
  rows=[]
  for j,g in enumerate(gold):
   for q in np.flatnonzero(C[j]<99):
    at=j*len(perms)+q;L=int(C[j,q]);a.verify(g,list(inverse[q,paths[at,:L]]))
   bs=int(C[j].min());q=int(C[j].argmin());path=paths[j*len(perms)+q,:bs] if bs<99 else np.array([],int)
   rows.append(dict(gold=j,best=bs,best_actions=inverse[q,path].tolist(),optimal_candidates=int((C[j]==a.dist[g]).sum()),costs=C[j].tolist()))
  r=dict(mode=mode,arm='conjugation',n=len(perms),permutations=perms.tolist(),logical_calls=count,unique_calls=unique,noptimal=int((C.min(1)==a.dist[gold]).sum()),noptimal_first20=int((C[:,:20].min(1)==a.dist[gold]).sum()),rows=rows);out.append(r);print({k:v for k,v in r.items() if k not in ('rows','permutations')},flush=True)
 (P/'enum_results.json').write_text(json.dumps(dict(source_sha256=hashfile(__file__),results=out,wall=time.time()-t),indent=2))
if __name__=='__main__':run()
