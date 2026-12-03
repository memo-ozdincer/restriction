import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
import numpy as np,json,time,gzip,itertools,argparse,sys,heapq,collections
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parent;N=6;I=sum(1<<((N+1)*i) for i in range(N));MASK=(1<<N)-1;A=None;AI=None;W=None;F=None;G=None;CAP=20000
def init(top):
 global A,AI,W,F,G
 d=json.load(open(P/f'{top}_inputs.json'));A=[tuple(x) for x in d['actions']];AI={x:i for i,x in enumerate(A)};F=[(k,tuple(p)) for k,p in d['frames']];G=len(A);W=dict(np.load(P/f'{top}_weights.npz'))
def move(s,a):
 i,j=A[a];return s^(((s>>(N*i))&MASK)<<(N*j))
def pack(m):return sum(int(m[i][j])<<(N*i+j) for i in range(N) for j in range(N))
def unpack(s):return ((np.uint64(s)>>np.arange(N*N,dtype=np.uint64))&1).astype(np.uint8).reshape(N,N)
def inv(m):
 x=m.copy();v=np.eye(N,dtype=np.uint8)
 for c in range(N):
  j=c+np.flatnonzero(x[c:,c])[0];x[[c,j]]=x[[j,c]];v[[c,j]]=v[[j,c]]
  for i in np.flatnonzero(x[:,c]):
   if i!=c:x[i]^=x[c];v[i]^=v[c]
 return v
def frames(s):
 m=unpack(s);im=inv(m);z=[m,im,m.T,im.T];return [pack(z[k][np.ix_(p,p)]) for k,p in F]
def back(seq,f):
 k,p=F[f];z=[(p[A[a][0]],p[A[a][1]]) for a in seq]
 if k in (1,2):z=z[::-1]
 if k in (2,3):z=[(j,i) for i,j in z]
 return [AI[x] for x in z]
def path(s,a):
 z=[s]
 for q in a:s=move(s,q);z.append(s)
 return z
def verify(s,a):
 # direct independent full truth table (6 bits).
 m=unpack(s);x=((np.arange(1<<N)[:,None]>>np.arange(N))&1).astype(np.uint8);z=(x@m.T)&1
 for k in a:i,j=A[k];z[:,j]^=z[:,i]
 assert np.array_equal(x,z) and path(s,a)[-1]==I
def fwd(ss):
 x=((np.asarray(ss,np.uint64)[:,None]>>np.arange(N*N,dtype=np.uint64))&1).astype('f')
 def lin(x,k):q='linear' if k==0 else 'linear_'+str(k);return x@W[q+'/w']+W[q+'/b']
 def elu(x):z=x.copy();m=z<0;z[m]=np.expm1(z[m]);return z
 for k in (0,3,6):
  s=lin(x,k);x=elu(s);x=elu(lin(x,k+1));x=elu(lin(x,k+2)+s)
 return lin(x,9)
def roll(roots,caps,temps,cache,limit,rng,mask_fn=None):
 cur=roots[:];seq=[[] for s in roots];status=['active']*len(cur);seen=[set() for _ in cur];calls=unique=0
 for tick in range(max(caps,default=0)+1):
  ids=[]
  for j,s in enumerate(cur):
   if status[j]!='active':continue
   if s==I:status[j]='solved'
   elif tick>=caps[j]:status[j]='bound'
   elif temps[j]==0 and s in seen[j]:status[j]='cycle'
   else:seen[j].add(s);ids.append(j)
  if not ids:break
  remaining=limit-calls
  if len(ids)>remaining:
   for j in ids[remaining:]:status[j]='budget'
   ids=ids[:remaining]
  if not ids:break
  calls+=len(ids);missing=list(dict.fromkeys(cur[j] for j in ids if cur[j] not in cache));unique+=len(missing)
  for i in range(0,len(missing),512):
   k=missing[i:i+512];cache.update(zip(k,fwd(k)))
  z=np.stack([cache[cur[j]] for j in ids]);tt=np.array([temps[j] for j in ids]);aa=z.argmax(1)
  if mask_fn is not None:
   for i,j in enumerate(ids):z[i]=mask_fn(cur[j],z[i],j)
   aa=z.argmax(1)
  for t in np.unique(tt):
   if t==0:continue
   q=np.flatnonzero(tt==t);v=(z[q]/t).astype(float);v-=v.max(1,keepdims=True);v=np.exp(v);v/=v.sum(1,keepdims=True);cdf=np.cumsum(v,1);cdf[:,-1]=1;aa[q]=(rng.random(len(q))[:,None]>cdf).sum(1)
  for j,a in zip(ids,aa):seq[j].append(int(a));cur[j]=move(cur[j],int(a))
 return seq,status,calls,unique
def fallback(s):
 m=unpack(s);seq=[];adj={i:[] for i in range(N)}
 for a,b in A:adj[a].append(b)
 def emit(a,b):seq.append(AI[a,b]);m[b]^=m[a]
 def swap(a,b):
  emit(a,b);emit(b,a);emit(a,b)
 def remote(a,b):
  q=[a];prev={a:None}
  for u in q:
   for v in adj[u]:
    if v not in prev:prev[v]=u;q.append(v)
  p=[b]
  while p[-1]!=a:p.append(prev[p[-1]])
  p=p[::-1];s=list(zip(p[:-2],p[1:-1]))
  for u,v in s:swap(u,v)
  emit(p[-2],p[-1])
  for u,v in s[::-1]:swap(u,v)
 for c in range(N):
  j=c+np.flatnonzero(m[c:,c])[0]
  if j!=c:
   remote(c,j);remote(j,c);remote(c,j)
  for i in list(np.flatnonzero(m[:,c])):
   if i!=c:remote(c,int(i))
 assert np.array_equal(m,np.eye(N,dtype=np.uint8));verify(s,seq);return seq
def initial(s,fr,rng):
 cache={};seq,st,calls,uniq=roll(fr,[64]*len(fr),[0]*len(fr),cache,100000,rng);p=[]
 for j,a in enumerate(seq):
  if st[j]=='solved':
   z=back(a,j);verify(s,z);p.append(dict(f=j,framed=a,seq=z))
 best=min((x['seq'] for x in p),key=len,default=None)
 if best is None:best=fallback(s)
 return p,best,dict(logical=calls,unique=uniq,raw=[dict(f=j,status=st[j],tail=a) for j,a in enumerate(seq)])
def search(s,fr,init,inc,mode,rng,budget=CAP):
 start=time.monotonic();best=inc[:];raw=[];calls=unique=0;cache={};wave=0;forced=0;best_meta=None
 pool=[]
 if mode=='prefix':
  for f in range(len(fr)):
   for a in range(G):pool.append((f,[a],0,dict(prefix_depth=1)))
   for a in range(G):
    for b in range(G):
     if b!=a:pool.append((f,[a,b],0,dict(prefix_depth=2)))
  # interleave frames, same depth then randomized permutation within depth.
  pool.sort(key=lambda z:(len(z[1]),z[1],z[0]))
 elif mode=='late':
  for row in sorted(init,key=lambda r:(len(r['framed']),r['f'])):
   f=row['f'];a=row['framed'];state=path(fr[f],a)
   for j in range(2,len(a)):
    for x in range(G):
     if x==a[j] or x==a[j-1]:continue
     pool.append((f,a[:j]+[x],0,dict(departure=j,original_length=len(a),original_path=a)))
  # all relevant actual successful paths, prioritize earliest original short solution, no oracle.
  # dedup identical framed prefix/state; preserve shortest prefix and earliest occurrence.
  seen={}
  for z in pool:
   f,a,t,m=z;s2=path(fr[f],a)[-1];k=(f,s2)
   if k not in seen or len(a)<len(seen[k][1]):seen[k]=z
  pool=list(seen.values())
 i=0
 while calls<budget:
  if mode=='static':
   cand=[(int(rng.integers(len(fr))),[],int(rng.choice([0,1,2,4,8])),{}) for _ in range(128)]
  else:
   if i>=len(pool):break
   cand=pool[i:i+128];i+=len(cand)
  roots=[];caps=[];ts=[];cc=[]
  for f,p,t,m in cand:
   if len(p)>=len(best):continue
   q=path(fr[f],p)[-1];roots.append(q);caps.append(max(0,len(best)-len(p)-1));ts.append(t);cc.append((f,p,t,m));forced+=len(p)
  seq,st,c,u=roll(roots,caps,ts,cache,budget-calls,rng);calls+=c;unique+=u;wave+=1
  for (f,p,t,m),a,status in zip(cc,seq,st):
   row=dict(f=f,prefix=p,temp=t,tail=a,status=status,**m)
   if status=='solved':
    q=back(p+a,f);verify(s,q);row['total']=len(q);row['seq']=q
    if len(q)<len(best):best=q;best_meta=row
   raw.append(row)
  if c==0 and mode=='static':break
 return dict(best=best,best_meta=best_meta,calls=calls,unique=unique,forced=forced,proposals=len(raw),waves=wave,seconds=time.monotonic()-start,raw=raw)
def one(tup):
 j,m,top=tup;t=time.monotonic();s=pack(m);fr=frames(s);rng=np.random.default_rng(12360400+j)
 init_,inc,ii=initial(s,fr,rng);out={}
 for k in ('static','prefix','late'):out[k]=search(s,fr,init_,inc,k,np.random.default_rng(12360500+j))
 q=P/f'{top}_runs';q.mkdir(exist_ok=True)
 with gzip.GzipFile(q/f'{j:03}.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(id=j,root=m,top=top,initial=ii,initial_paths=init_,incumbent=inc,arms=out),separators=(',',':')).encode())
 ans=dict(id=j,incumbent=len(inc),**{k:len(v['best']) for k,v in out.items()},metrics={k:{a:v[a] for a in ('calls','unique','forced','proposals','seconds')} for k,v in out.items()},late_depth=out['late']['best_meta'].get('departure') if out['late']['best_meta'] else None)
 print(top,j,len(inc),*(len(v['best']) for v in out.values()),round(time.monotonic()-t,2),flush=True);return ans
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--top',choices=('L','T'),required=True);p.add_argument('--workers',type=int,default=100);p.add_argument('--smoke',action='store_true');a=p.parse_args()
 d=json.load(open(P/f'{a.top}_inputs.json'));rows=[(i,m,a.top) for i,m in enumerate(d['gold'])];rows=rows[:1] if a.smoke else rows;t=time.monotonic()
 if a.workers==1:init(a.top);r=[one(z) for z in rows]
 else:
  with ProcessPoolExecutor(a.workers,initializer=init,initargs=(a.top,)) as e:r=list(e.map(one,rows))
 (P/f'{a.top}_summary.json').write_text(json.dumps(dict(rows=r,seconds=time.monotonic()-t),indent=2))
