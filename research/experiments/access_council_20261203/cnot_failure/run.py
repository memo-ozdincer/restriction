import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np,itertools,math,json,time,argparse,collections
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parent;D=np.load(P/'inputs.npz');T=D['T'];M=D['matrices'];Z=D['logits'];ROOTS=D['roots'];BD=D['budgets'];ORB=D['orbit_ids'];GOAL=int(D['goal']);G=12;A=list(itertools.permutations(range(4),2));AI={a:i for i,a in enumerate(A)};PERMS=list(itertools.permutations(range(4)));N=1024
ARMS=('T1','T2','T4','T8','failure-path','all-path','failure-endpoint','frame-T1')
def lsoft(z,temp):
 x=(z/temp).astype(np.float64);return x-np.logaddexp.reduce(x,axis=1)[:,None]
LP={t:lsoft(Z,t) for t in [1,2,4,8]}
CDF={t:np.cumsum(np.exp(p),axis=1) for t,p in LP.items()}
for c in CDF.values():c[:,-1]=1
def choose_log(xs,u):
 v=np.asarray(xs,float);m=v.max();assert np.isfinite(m)
 p=np.exp(v-m);c=np.cumsum(p);x=float(u)*c[-1];j=int(np.searchsorted(c,x,side='right'));j=min(j,len(v)-1)
 assert np.isfinite(v[j]);return j
def replay(root,s):
 c=root
 for a in s:c=int(T[c,a])
 return c
def truth(root,s):
 x=np.arange(16);m=M[root];y=np.array([sum((sum(int(m[i,j])*(u>>j&1) for j in range(4))%2)<<i for i in range(4)) for u in x],np.int32)
 for a in s:
  i,j=A[int(a)];y^=((y>>i)&1)<<j
 return np.array_equal(y,x)
def back(path,fi):
 k,p=divmod(fi,len(PERMS));q=PERMS[p];z=[(q[A[a][0]],q[A[a][1]]) for a in path]
 if k in (1,2):z.reverse()
 if k in (1,3):z=[(j,i) for i,j in z]
 return [AI[x] for x in z]
def base_logp(root,path):
 s=root;q=0.
 for a in path:q+=LP[1][s,a];s=int(T[s,a])
 return q
class Node:
 __slots__=('s','kids','rem')
 def __init__(self,s):self.s=s;self.kids={};self.rem=0.
def scores(node):
 s=LP[1][node.s].copy()
 for a,ch in node.kids.items():s[a]+=ch.rem
 return s
def insert(root,path):
 chain=[root];n=root
 for a in path:
  if a not in n.kids:n.kids[a]=Node(int(T[n.s,a]))
  n=n.kids[a];chain.append(n)
 assert n.rem==0 and not n.kids
 n.rem=-np.inf
 for n in reversed(chain[:-1]):
  old=n.rem;n.rem=float(np.logaddexp.reduce(scores(n)));assert n.rem<=old+1e-12
def sample_trie(root,d,us):
 node=root;s=root.s;path=[];lp=0.
 for t in range(d):
  if node is None:a=int(np.searchsorted(CDF[1][s],us[t],side='right'))
  else:a=choose_log(scores(node),us[t]);node=node.kids.get(a)
  path.append(a);lp+=LP[1][s,a];s=int(T[s,a])
 return path,s,float(lp)
def forward(root,d):
 v=np.full(len(T),-np.inf);v[root]=0.;out=[v]
 # CNOT actions are self-inverse, T[e,a] predecessor under action a.
 for t in range(d):
  v=np.logaddexp.reduce(v[T]+LP[1][T,np.arange(G)],axis=1);out.append(v)
  assert abs(float(np.logaddexp.reduce(v)))<1e-10
 return np.asarray(out)
class Tree:
 def __init__(self,weights):
  self.n=1<<(len(weights)-1).bit_length();self.w=np.full(2*self.n,-np.inf);self.w[self.n:self.n+len(weights)]=weights
  l=self.n
  while l>1:l//=2;self.w[l:2*l]=np.logaddexp(self.w[2*l:4*l:2],self.w[2*l+1:4*l:2])
 @property
 def mass(self):return float(self.w[1])
 def sample(self,u):
  i=1;v=float(u)
  assert np.isfinite(self.w[i])
  while i<self.n:
   a,b=self.w[2*i],self.w[2*i+1]
   if not np.isfinite(a):i=2*i+1;continue
   if not np.isfinite(b):i=2*i;continue
   p=math.exp(min(0.,a-self.w[i]))
   if v<p:v=v/p if p>0 else 0.;i=2*i
   else:v=(v-p)/(1-p) if p<1 else 0.;i=2*i+1
   v=min(max(v,0.),np.nextafter(1.,0.))
  return i-self.n
 def exclude(self,j):
  i=self.n+j;assert np.isfinite(self.w[i]);self.w[i]=-np.inf
  while i>1:i//=2;self.w[i]=np.logaddexp(self.w[2*i],self.w[2*i+1])
def backward(v,e,d,us):
 # Exact path distribution conditional on sampled terminal endpoint.
 s=e;path=[]
 for t in reversed(range(1,d+1)):
  pred=T[s];p=v[t-1,pred]+LP[1][pred,np.arange(G)];assert abs(float(np.logaddexp.reduce(p))-v[t,s])<1e-9
  a=choose_log(p,us[d-t]);path.append(a);s=int(pred[a])
 return path[::-1],s
def ordinary(root,d,us,temp,frame_ids=None):
 p=len(us);s=np.full(p,root,np.int32) if frame_ids is None else ORB[np.flatnonzero(ROOTS==root)[0],frame_ids].copy();seq=np.empty((p,d),np.uint8);lp=np.zeros(p)
 for t in range(d):
  a=(us[:,t,None]>CDF[temp][s]).sum(1);seq[:,t]=a;lp+=LP[1][s,a];s=T[s,a]
 if frame_ids is not None:
  z=np.array([back(list(map(int,x)),int(f)) for x,f in zip(seq,frame_ids)],np.uint8);ss=np.full(p,root,np.int32)
  for t in range(d):ss=T[ss,z[:,t]]
  assert np.array_equal(ss==GOAL,s==GOAL);seq=z;s=ss
  # native path probability in original coordinates, not proposal probability.
  lp=np.array([base_logp(root,x) for x in seq])
 return seq,s,lp
def summary(seq,terminal,lp,rem,frames,d,root):
 ok=terminal==GOAL;fail=~ok;keyset=set();fset=set();endset=set();dupF=dupE=0;seenSuccess=set()
 for i,p in enumerate(seq):
  k=bytes(p)
  if fail[i]:
   dupF+=k in fset;fset.add(k);dupE+=int(terminal[i]) in endset;endset.add(int(terminal[i]))
  else:
   assert truth(root,p);seenSuccess.add(k)
  keyset.add(k)
 hits=np.flatnonzero(ok);first=int(hits[0]+1) if len(hits) else None
 return dict(success=int(ok.sum()),first=first,unique_paths=len(keyset),unique_failures=len(fset),repeat_failed_paths=dupF,unique_failed_endpoints=len(endset),repeat_failed_endpoints=dupE,unique_success_paths=len(seenSuccess),first_native_logp=float(lp[first-1]) if first else None,first_log_remaining=float(rem[first-1]) if first else None,final_log_remaining=float(rem[-1]),coverage={str(n):bool(first is not None and first<=n) for n in [1,4,16,32,64,128,256,512,1024]})
def one(args):
 i,n=args;root=int(ROOTS[i]);d=int(BD[i]);rng=np.random.default_rng(12760300+i);U=rng.random((n,d+1));fids=rng.integers(96,size=n);vv=forward(root,d);qlog=float(vv[d,GOAL]);qrank=int(np.sum(vv[d]>qlog))+1;reach=int(np.isfinite(vv[d]).sum())
 out={};raw={};t0=time.monotonic()
 for arm in ARMS:
  rem=np.zeros(n);frames=np.full(n,-1,np.int16);samp=None
  if arm.startswith('T'):
   temp=int(arm[1:]);seq,terminal,lp=ordinary(root,d,U[:,:d],temp)
  elif arm=='frame-T1':
   frames=fids.astype(np.int16);seq,terminal,lp=ordinary(root,d,U[:,:d],1,frames)
  elif arm in ('failure-path','all-path'):
   tr=Node(root);seq=np.empty((n,d),np.uint8);terminal=np.empty(n,np.int32);lp=np.empty(n);excluded=set()
   for j in range(n):
    rem[j]=tr.rem
    if arm=='failure-path':assert rem[j]>=qlog-1e-9
    p,s,l=sample_trie(tr,d,U[j,:d]);seq[j]=p;terminal[j]=s;lp[j]=l
    zz=bytes(seq[j]);assert zz not in excluded
    if s!=GOAL or arm=='all-path':insert(tr,p);excluded.add(zz)
   raw[arm+'-end_log_remaining']=np.array(tr.rem)
  elif arm=='failure-endpoint':
   tree=Tree(vv[d]);seq=np.empty((n,d),np.uint8);terminal=np.empty(n,np.int32);lp=np.empty(n);excluded=set()
   for j in range(n):
    rem[j]=tree.mass;assert rem[j]>=qlog-1e-9
    e=tree.sample(U[j,d]);assert e<len(T) and e not in excluded
    p,s=backward(vv,e,d,U[j,:d]);assert s==root and replay(root,p)==e
    seq[j]=p;terminal[j]=e;lp[j]=base_logp(root,p)
    if e!=GOAL:tree.exclude(e);excluded.add(e)
   raw[arm+'-end_log_remaining']=np.array(tree.mass)
  else:raise ValueError(arm)
  assert np.isfinite(lp).all() and np.isfinite(rem).all()
  out[arm]=summary(seq,terminal,lp,rem,frames,d,root)
  raw.update({arm+'-actions':seq,arm+'-terminal':terminal,arm+'-native_logp':lp,arm+'-log_remaining':rem,arm+'-frames':frames})
 # failure and all-path arms must agree until first success (same uniforms and exclusion).
 a=out['failure-path']['first'];b=out['all-path']['first'];assert a==b
 k=n if a is None else a;assert np.array_equal(raw['failure-path-actions'][:k],raw['all-path-actions'][:k])
 # Full replay every path on transition graph, independent full truth-table check already every success.
 for arm in ARMS:
  x=np.full(n,root,np.int32)
  for t in range(d):x=T[x,raw[arm+'-actions'][:,t]]
  assert np.array_equal(x,raw[arm+'-terminal'])
 raw.update(root=np.array(root),budget=np.array(d),target_logq=np.array(qlog),target_endpoint_rank=np.array(qrank),reachable_endpoints=np.array(reach),endpoint_logdist=vv[d])
 q=P/'runs';q.mkdir(exist_ok=True);np.savez_compressed(q/f'{i:03}.npz',**raw)
 result=dict(i=i,root=root,budget=d,q_log=qlog,q_exact=float(np.exp(qlog)),q_archive=float(D['old_q'][i]),target_endpoint_rank=qrank,reachable_endpoints=reach,dp_transitions=d*len(T)*G,arms=out,seconds=time.monotonic()-t0)
 print(i,root,d,'rank',qrank,'first',[(a,out[a]['first']) for a in ARMS],round(result['seconds'],2),flush=True)
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=6);p.add_argument('--smoke',action='store_true');a=p.parse_args();rows=[(i,1024) for i in range(len(ROOTS))];rows=rows[:1] if a.smoke else rows;t=time.monotonic()
 if a.workers==1:r=[one(x) for x in rows]
 else:
  with ProcessPoolExecutor(a.workers) as e:r=list(e.map(one,rows))
 (P/('smoke_summary.json' if a.smoke else 'summary.json')).write_text(json.dumps(dict(rows=r,seconds=time.monotonic()-t),indent=2))
