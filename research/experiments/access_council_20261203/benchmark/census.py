import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np,itertools,sys,hashlib,json,time,collections
from pathlib import Path
P=Path(__file__).resolve().parent;BASE=P.parents[1]/'standard_discovery_20261203/circuits';sys.path.insert(0,str(BASE));import alpha_access as b
TEMPS=[1,2,4,8];ALPHAS=[0,.25,.5,1];NS=[1,4,16,64,256]
def legal(n,top):
 if top=='L':pairs=[(i,i+1) for i in range(n-1)]
 elif top=='T':pairs=[(0,1),(1,2),(1,3)]+[(i,i+1) for i in range(3,n-1)]
 elif top=='Y':
  head=n//2 if n%2==0 else (n+1)//2;pairs=[(i,i+1) for i in range(head)]
  pairs += [(head-1,head+1)] if n%2==0 else [(head-2,head+1)]
  pairs += [(i,i+1) for i in range(head+1,n-1)]
 else:raise ValueError(top)
 return [q for a,c in pairs for q in [(a,c),(c,a)]]
def load(n,top):
 path=b.R/f'trained_models/Card_{n}/top-id/alphacnot_{n}{top}_id.pkl';d=b.Safe(open(path,'rb')).load()
 cfg=d['config'];assert cfg['n']==n and cfg['topology']==top and cfg['architecture']=='residual' and cfg['observation']=='matrix' and cfg['activation']=='elu' and (cfg.get('terminal_mode')=='identity-only' or cfg.get('terminal')=='identity');w=d['state']['params']['pi'];assert len(w)==10
 assert all(type(x) is np.ndarray and x.dtype==np.float32 and np.isfinite(x).all() for z in w.values() for x in z.values())
 assert w['linear_9']['b'].shape==(len(legal(n,top)),)
 return w,dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),config=cfg)
def key(m):return sum(int(m[i,j])<<(len(m)*i+j) for i in range(len(m)) for j in range(len(m)))
def inv(m):
 n=len(m);q=m.copy();v=np.eye(n,dtype=np.uint8)
 for i in range(n):
  j=i+np.flatnonzero(q[i:,i])[0];q[[i,j]]=q[[j,i]];v[[i,j]]=v[[j,i]]
  for j in np.flatnonzero(q[:,i]):
   if j!=i:q[j]^=q[i];v[j]^=v[i]
 return v
def aut(n,A):
 s=set(A);return [p for p in itertools.permutations(range(n)) if {(p[i],p[j]) for i,j in A}==s]
def frame(m,k,p):
 z=m if k==0 else inv(m) if k==1 else m.T if k==2 else inv(m).T
 return z[np.ix_(p,p)]
def graph(n,A):
 ident=key(np.eye(n,dtype=np.uint8));Q=[ident];idx={ident:0};D=[0]
 for s in Q:
  for i,j in A:
   t=s^(((s>>(n*i))&((1<<n)-1))<<(j*n))
   if t not in idx:idx[t]=len(Q);Q.append(t);D.append(D[idx[s]]+1)
 M=(np.array(Q,np.uint64)[:,None]>>np.arange(n*n,dtype=np.uint64)&1).astype(np.uint8).reshape(-1,n,n)
 TL=[];TR=[]
 for i,j in A:
  u=M.copy();u[:,j]^=u[:,i];TL.append([idx[key(m)] for m in u])
  v=M.copy();v[:,:,i]^=v[:,:,j];TR.append([idx[key(m)] for m in v])
 T=np.array(TL+TR,np.int32).T;D=np.array(D,np.int8)
 assert len(M)==20160 and (D[T]>=D[:,None]-1).all() and (D[T]<=D[:,None]+1).all()
 return M,idx,D,T
def psoft(z,t):
 z=(z/t).astype(float);z-=z.max(1,keepdims=True);z=np.exp(z);return z/z.sum(1,keepdims=True)
def dp(p,T,D):
 # p F×S×2G, same frame index after each step, alpha handles persistence separately
 f,n,g=p.shape;q=np.zeros((f,n));q[:,0]=1
 for d in range(1,int(D.max())+1):
  ids=np.flatnonzero(D==d);nxt=T[ids];v=q[:,nxt]*(D[nxt]==d-1)[None]
  q[:,ids]=(p[:,ids]*v).sum(2)
 return q
def persist(p,T,D,alpha):
 f,n,g=p.shape;q=np.zeros((f,n));q[:,0]=1
 for d in range(1,int(D.max())+1):
  ids=np.flatnonzero(D==d);nxt=T[ids];v=((1-alpha)*q[:,nxt]+alpha*q.mean(0)[nxt][None])*(D[nxt]==d-1)[None]
  q[:,ids]=(p[:,ids]*v).sum(2)
 return q
def summ(q,ids):
 v=np.clip(q[ids],0,1);return dict(n=len(v),mean=float(v.mean()) if len(v) else None,q01=int((v>.01).sum()),q90=int((v>.9).sum()),passN={str(n):float((1-(1-v)**n).mean()) if len(v) else None for n in NS})
def verify(m,actions,A):
 g=len(A);L=[];R=[]
 for a in actions:(L if a<g else R).append(A[a%g])
 seq=L+R[::-1]
 x=np.arange(1<<len(m));bits=((x[:,None]>>np.arange(len(m)))&1).astype(np.uint8);ys=(bits@m.T)&1
 for i,j in seq:ys[:,j]^=ys[:,i]
 return np.array_equal(ys,bits),seq
def actual_witness(s,pm,T,D,M,A,frames,alpha,temp,q,seed=7712):
 rng=np.random.default_rng(seed);f=len(frames)
 for rep in range(10000):
  cur=s;fi=int(rng.integers(f));actions=[];fs=[]
  for _ in range(int(D[s])):
   a=int(rng.choice(len(T[0]),p=pm[fi,cur]));fs.append(dict(frame=fi,state=int(cur),action=a,p=float(pm[fi,cur,a])));cur=int(T[cur,a]);actions.append(a)
   if rng.random()<alpha:fi=int(rng.integers(f))
  if cur==0:
   ok,seq=verify(M[s],actions,A);assert ok
   return dict(root_id=int(s),matrix=M[s].tolist(),distance=int(D[s]),attempts=rep+1,temperature=temp,alpha=alpha,raw=fs,verified_native_seq=seq,dynamic_q=float(q[s]))
 return None
def run(top):
 n=4;A=legal(n,top);G=len(A);AI={x:i for i,x in enumerate(A)};M,idx,D,T=graph(n,A);w,meta=load(n,top);auts=aut(n,A);frames=[(k,p) for k in range(4) for p in auts];F=len(frames)
 logits=np.concatenate([b.forward(w,m.reshape(len(m),-1).astype('f')) for m in np.array_split(M,32)])
 ids=np.empty((F,len(M)),np.int32);am=np.empty((F,G),np.int32)
 im=np.stack([inv(m) for m in M])
 for fi,(k,p) in enumerate(frames):
  f=M if k==0 else im if k==1 else M.transpose(0,2,1) if k==2 else im.transpose(0,2,1);fm=f[:,p,:][:,:,p];ids[fi]=[idx[key(x)] for x in fm]
  for j,(a,c) in enumerate(A):
   u,v=p[a],p[c]
   if k in (2,3):u,v=v,u
   am[fi,j]=AI[u,v]+(G if k in (1,2) else 0)
   assert np.array_equal(ids[fi,T[:,am[fi,j]]],T[ids[fi],j])
 assert np.array_equal(D[ids],np.broadcast_to(D[None],ids.shape))
 gold=np.array([idx[key(np.load(f,allow_pickle=False).astype(np.uint8))] for f in sorted((b.R/'Gold Matrices/Card_4').glob('*.npy'))]);assert len(gold)==100
 all_ids=np.arange(len(M));qs={};allpm={};staticmax=np.zeros(len(M));records={};
 for temp in TEMPS:
  prob=psoft(logits,temp);pm=np.zeros((F,len(M),2*G),float)
  for i in range(F):pm[i,:,am[i]]=prob[ids[i]].T
  assert np.allclose(pm.sum(2),1)
  qstatic=dp(pm,T,D);qn=qstatic[0];assert np.allclose(qstatic,qn[ids],atol=1e-12)
  qs[(temp,'static')]=qstatic.mean(0);qs[(temp,'staticmax')]=qstatic.max(0);qs[(temp,'native')]=qn;staticmax=np.maximum(staticmax,qstatic.max(0))
  allpm[temp]=pm
  for type_,p in [('all',pm),('conjugate',pm[:len(auts)])]:
   for alpha in ALPHAS[1:]:
    q=persist(p,T,D,alpha).mean(0);qs[(temp,f'{type_}-{alpha}')]=q
 starved=np.flatnonzero(1-(1-staticmax)**64<.1)
 print(top,'diameter',D.max(),'frames',F,'starved',len(starved),flush=True)
 for (temp,typ),q in qs.items():
  records[f'T{temp}-{typ}']=dict(all=summ(q,all_ids),gold=summ(q,gold),starved=summ(q,starved),starved_rescue=int(((1-(1-q[starved])**64)>.5).sum()))
 best=max(((r['starved_rescue'],k) for k,r in records.items() if '-all-' in k or '-conjugate-' in k),default=(0,None));best_all=sorted([(r['all']['passN']['64'],k) for k,r in records.items()],reverse=True)[:8]
 print('best starved rescue',best,'best all',best_all,flush=True)
 # Representative successful trajectory only if actual dynamic accessible on static-starved case.
 witness=None
 if best[0]:
  k=best[1];z=k.split('-');temp=int(z[0][1:]);typ=z[1];alpha=float(z[2]);q=qs[(temp,f'{typ}-{alpha}')];s=int(starved[np.argmax(q[starved])]);p=allpm[temp];ff=frames
  if typ=='conjugate':p=p[:len(auts)];ff=ff[:len(auts)]
  witness=actual_witness(s,p,T,D,M,A,ff,alpha,temp,q)
  if witness:witness['static_oracle_q']=float(staticmax[s])
 out=dict(top=top,meta=meta,actions=A,automorphisms=auts,frames=frames,diameter=int(D.max()),distance_counts=collections.Counter(map(int,D)),starved_count=len(starved),gold_starved=int(np.isin(gold,starved).sum()),records=records,best_starved_rescue=best,best_all=best_all,witness=witness)
 np.savez_compressed(P/f'{top}_raw.npz',matrix=M,distance=D,T=T,frames=ids,action_map=am,staticmax=staticmax,gold=gold,starved=starved,**{f'T{k[0]}-{k[1]}':v for k,v in qs.items()})
 (P/f'{top}_summary.json').write_text(json.dumps(out,indent=2));return out
if __name__=='__main__':
 t=time.monotonic();out={top:run(top) for top in ('L','Y')};(P/'summary.json').write_text(json.dumps(dict(topologies=out,seconds=time.monotonic()-t),indent=2))
