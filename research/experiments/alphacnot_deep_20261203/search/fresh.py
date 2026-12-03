from enumerate import *
from rollout import rollout
def inverse(m):
 r=a.state(m);inv=[1<<i for i in range(N)]
 for i in range(N):
  k=next(j for j in range(i,N) if r[j]&(1<<i));r[i],r[k]=r[k],r[i];inv[i],inv[k]=inv[k],inv[i]
  for j in range(N):
   if j!=i and r[j]&(1<<i):r[j]^=r[i];inv[j]^=inv[i]
 assert r==[1<<i for i in range(N)]
 return sum(x<<(N*i) for i,x in enumerate(inv))
def transpose(m):return sum(((int(m)>>(i*N+j))&1)<<(j*N+i) for i in range(N) for j in range(N))
def generate():
 gold=a.U[:100];p=list(itertools.permutations(range(N)));base=np.array(list(set(int(x) for v in gold for x in (v,inverse(v),transpose(v),transpose(inverse(v))))),np.uint32)
 banned=set(int(x) for q in p for x in conjugate(base,q));rng=np.random.default_rng(7712303);fresh=[]
 while len(fresh)<100:
  v=int(rng.integers(1<<(N*N)))
  if v not in banned and a.dist[v]!=255:fresh.append(v);banned.add(v)
 fresh=np.array(fresh,np.uint32);np.save(P/'fresh_roots.npy',fresh,allow_pickle=False);print('fresh',len(fresh),'excluded Gold orbits',len(banned)-100,flush=True)
 return fresh
def exact(w,fresh):
 seen=set(fresh.tolist());q=list(seen);pos=0
 while pos<len(q):
  z=q[pos];pos+=1
  for v in a.moves([z])[0]:
   if a.dist[v]==a.dist[z]-1 and int(v) not in seen:seen.add(int(v));q.append(int(v))
 states=np.array(sorted(seen,key=lambda x:(a.dist[x],x)),np.uint32);assert states[0]==ROOT;d=a.dist[states].astype(int);idx={int(s):i for i,s in enumerate(states)};T=np.array([[idx.get(int(z),i) for z in zn] for i,zn in enumerate(a.moves(states))]);gd=[idx[int(z)] for z in fresh]
 probs=psoft(a.forward(w,states),1);v,pre,gc,force,act,good=a.b.exact_dp(probs,T,d)
 return [dict(gold=i,state=a.state(fresh[i]),dist=int(d[j]),native=v[j].tolist(),prefix=pre[j].tolist(),greedy_overrides=int(gc[j])) for i,j in enumerate(gd)]
def main():
 t=time.time();fresh=generate();out=[];exactrows={};enum=[]
 for mode in ('inf','mix'):
  w,meta=a.b.read_checkpoint(a.R/f'trained_models/Card_5/identity-{mode}/alphacnot_5ALL_id.pkl',5);w=w['pi'];exactrows[mode]=exact(w,fresh)
  for k in [1,2]:
   pref=np.array(list(itertools.product(range(G),repeat=k)),int);n=len(pref);orig=np.repeat(fresh,n);costs,paths,count,unique=solve(w,orig,np.tile(pref,(100,1)));C=costs.reshape(100,n);bs=C.min(1);rows=[]
   for j,g in enumerate(fresh):
    at=j*n+int(C[j].argmin());rows.append(dict(gold=j,best=int(bs[j]),best_actions=paths[at,:int((paths[at]>=0).sum())].tolist(),optimal_candidates=int((C[j]==a.dist[g]).sum()),costs=C[j].tolist()))
   r=dict(mode=mode,arm=f'prefix{k}',n=n,logical_calls=count,unique_calls=unique,noptimal=int((bs==a.dist[fresh]).sum()),rows=rows);enum.append(r);print({k:v for k,v in r.items() if k!='rows'},flush=True)
  for arm in ('greedy','prefix1','prefix2','T1','T4','T8'):
   r=rollout(w,fresh,mode,arm);out.append(r); print({k:v for k,v in r.items() if k!='rows'},flush=True)
 with gzip.open(P/'fresh_results.json.gz','wt') as f:json.dump(dict(seed=7712303,root=np.asarray(fresh).tolist(),root_sha256=hashfile(P/'fresh_roots.npy'),exact=exactrows,enumeration=enum,rollout=out,wall=time.time()-t),f)
if __name__=='__main__':main()
