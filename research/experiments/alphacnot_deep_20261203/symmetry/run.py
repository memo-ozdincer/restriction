"""Exact wire-conjugation diagnostic for actual AlphaCNOT; no upstream imports."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,itertools,json,hashlib,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;S=P.parent.parent/'standard_discovery_20261203/circuits';sys.path.insert(0,str(S));import alpha_access as b
N=5;ACT=list(itertools.permutations(range(N),2));G=len(ACT);AI={v:i for i,v in enumerate(ACT)};ROOT=sum(1<<(i*N+i) for i in range(N));D=np.memmap('/tmp/alpha5_dist.bin','r',dtype=np.uint8) if False else np.memmap('/tmp/alpha5_dist.bin',mode='r',dtype=np.uint8);PERMS=list(itertools.permutations(range(N)));assert PERMS[0]==tuple(range(N));b.N=N;b.G=G

def pack(m):return int(np.sum(np.asarray(m,dtype=np.uint32).ravel()<<np.arange(N*N,dtype=np.uint32)))
def mat(x):return ((np.asarray(x,dtype=np.uint32)[:,None]>>np.arange(N*N,dtype=np.uint32))&1).astype('f')
def state(x):return [(int(x)>>(N*i))&31 for i in range(N)]
def moves(x):
 x=np.asarray(x,dtype=np.uint32);return np.stack([x^(((x>>(N*i))&31)<<(N*j)) for i,j in ACT],-1)
def conj(x,p):
 # p maps old wire index to new index; simultaneous row/column renaming.
 x=np.asarray(x,dtype=np.uint32);out=np.zeros_like(x)
 for i in range(N):
  for j in range(N):out|=((x>>(i*N+j))&1)<<(p[i]*N+p[j])
 return out

def closure(roots):
 seen=set(map(int,roots));front=np.array(sorted(seen),np.uint32)
 while len(front):
  z=moves(front);sub=np.unique(z[D[z].astype(int)==D[front,None].astype(int)-1]);todo=[int(s) for s in sub if int(s) not in seen];seen.update(todo);front=np.array(todo,np.uint32)
 return np.array(sorted(seen,key=lambda x:(int(D[x]),x)),np.uint32)
def forward(w,s):return np.concatenate([b.forward(w,mat(v)) for v in np.array_split(np.asarray(s),max(1,int(np.ceil(len(s)/1024))))])
def verify(root,seq):
 rows=state(root);truth=[sum(((r&x).bit_count()%2)<<i for i,r in enumerate(rows)) for x in range(1<<N)]
 for a in seq:
  i,j=ACT[a];truth=[v^(((v>>i)&1)<<j) for v in truth]
 return truth==list(range(1<<N))
def greedy(w,roots):
 cur=np.array(roots,np.uint32);active=np.ones(len(cur),bool);seen=[set() for _ in cur];seq=[[] for _ in cur];status=['active']*len(cur);cache={}
 for t in range(64):
  ids=[]
  for i,x in enumerate(cur):
   if not active[i]:continue
   if x==ROOT:active[i]=False;status[i]='solved';continue
   if int(x) in seen[i]:active[i]=False;status[i]='cycle';continue
   seen[i].add(int(x));ids.append(i)
  if not ids:break
  x=cur[ids];todo=np.array([v for v in np.unique(x) if int(v) not in cache],np.uint32)
  if len(todo):cache.update(zip(map(int,todo),forward(w,todo).argmax(1)))
  aa=np.array([cache[int(v)] for v in x],int);z=moves(x)
  for i,a in zip(ids,aa):seq[i].append(int(a))
  cur[ids]=z[np.arange(len(x)),aa]
 for i in range(len(cur)):
  if status[i]=='active':status[i]='solved' if cur[i]==ROOT else 'timeout'
  if status[i]=='solved':assert verify(roots[i],seq[i])
 return seq,status,len(cache)
def transback(seq,p):
 inv=np.argsort(p);return [AI[(int(inv[ACT[a][0]]),int(inv[ACT[a][1]]))] for a in seq]
def main():
 t=time.time();goldids=[21,23];gold=[pack(np.load(b.R/f'Gold Matrices/Card_5/matrix_{i:03}.npy',allow_pickle=False)) for i in goldids];old=closure(gold);roots=np.array([int(conj([s],p)[0]) for s in gold for p in PERMS],np.uint32);assert np.array_equal(D[roots],np.repeat(D[gold],len(PERMS)));U=np.unique(np.concatenate([conj(old,p) for p in PERMS]));U=U[np.argsort(D[U],kind='stable')];assert U[0]==ROOT;print('union',len(old),len(U),flush=True)
 lookup={int(v):i for i,v in enumerate(U)};dist=D[U].astype(int);T=np.empty((len(U),G),int)
 for i in range(0,len(U),4096):
  z=moves(U[i:i+4096]);m=D[z].astype(int)==dist[i:i+len(z),None]-1
  for r,zz in enumerate(z):
   for a,v in enumerate(zz):T[i+r,a]=lookup[int(v)] if m[r,a] else i+r
  assert np.all(D[z[m]].astype(int)==np.broadcast_to(dist[i:i+len(z),None]-1,z.shape)[m])
 gid=[lookup[int(r)] for r in roots];out={}
 for mode in ('mix','inf'):
  w,meta=b.read_checkpoint(b.R/f'trained_models/Card_5/identity-{mode}/alphacnot_5ALL_id.pkl',5);logits=forward(w['pi'],U).astype(float);p=np.exp(logits-logits.max(1,keepdims=True));p/=p.sum(1,keepdims=True);v,pre,gc,force,act,good=b.exact_dp(p,T,dist);seq,status,calls=greedy(w['pi'],roots);rows=[]
  for i,(s,gid_) in enumerate(zip(roots,gid)):
   src=gold[i//len(PERMS)];p_=PERMS[i%len(PERMS)];back=transback(seq[i],p_)
   if status[i]=='solved':assert verify(src,back)
   rows.append(dict(gold=goldids[i//len(PERMS)],perm=list(p_),state=state(s),distance=int(D[s]),native=v[gid_].tolist(),prefix=pre[gid_].tolist(),greedy=len(seq[i]) if status[i]=='solved' else -1,status=status[i],actual=seq[i],translated=back,root_prob=p[gid_].tolist()))
  out[mode]=dict(meta=meta,inference_states=len(U),greedy_states=calls,rows=rows)
  for g in goldids:
   r=[v for v in rows if v['gold']==g];print(mode,g,'q0 min/med/max',min(x['native'][0] for x in r),np.median([x['native'][0] for x in r]),max(x['native'][0] for x in r),'greedy optimal',sum(x['greedy']==x['distance'] for x in r),flush=True)
 (P/'results.json').write_text(json.dumps(dict(gold=goldids,union_count=len(U),union_sha256=hashlib.sha256(U.tobytes()).hexdigest(),distance_sha256=hashlib.sha256(Path('/tmp/alpha5_dist.bin').read_bytes()).hexdigest(),wall_seconds=time.time()-t,models=out),indent=2))
if __name__=='__main__':main()
