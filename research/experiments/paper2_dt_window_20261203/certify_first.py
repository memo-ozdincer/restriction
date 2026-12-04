from pathlib import Path
from fractions import Fraction as Q
import numpy as np,scipy.sparse as sp,json,time
P=Path(__file__).resolve().parent;W=np.load(P/'weights.npz')
N=161;B=64;D=N*64;K=12;z=np.load(P/'refined_center.npy').T
c=np.concatenate([z[:B],np.tile(z[256],(N-2*B,1)),z[-B:]]).reshape(-1,1)
tiny=Q(1,2**1000);u=Q(1,2**53)
def gamma(n):
 assert n*u<1
 return n*u/(1-n*u)
def norm(a):
 if a.shape[1]==1:
  return Q(float(np.max(np.abs(a.toarray() if sp.issparse(a) else a))))
 b=abs(a)
 if sp.issparse(b):s=np.asarray(b.sum(axis=1)).ravel()
 else:s=b.sum(axis=1)
 return (Q(float(s.max()))+tiny*a.shape[1])/(1-gamma(2*a.shape[1]+2))
def n(a):return norm(a[0])+a[1]
def mat(w):
 C1,C0,_=w.shape;rows=[];cols=[];v=[]
 for k in range(3):
  i=np.arange(N);j=i+k-1;ok=(j>=0)&(j<N);i=i[ok];j=j[ok];ri=np.arange(C1);ci=np.arange(C0);ww=w[:,:,k].ravel()
  rows.append(np.broadcast_to(i[:,None,None]*C1+ri[None,:,None],(len(i),C1,C0)).ravel());cols.append(np.broadcast_to(j[:,None,None]*C0+ci[None,None,:],(len(i),C1,C0)).ravel());v.append(np.tile(ww,len(i)))
 a=sp.csr_matrix((np.concatenate(v),(np.concatenate(rows),np.concatenate(cols))),shape=(N*C1,N*C0));a.eliminate_zeros();return a,Q(0)
def mul(a,b):
 x,e=a;y,f=b;nx=norm(x);ny=norm(y);m=x@y
 if sp.issparse(m):m.eliminate_zeros()
 rnd=gamma(2*x.shape[1]+2)*nx*ny+tiny*x.shape[1]*y.shape[1]
 return m,e*ny+nx*f+e*f+rnd
def add(a,b):
 x,e=a;y,f=b
 return x+y,e+f+u*(norm(x)+norm(y))+tiny*x.shape[1]
def mask(a,s):
 x,e=a
 if sp.issparse(x):return sp.diags(s.astype(float))@x,e
 return x*s[:,None],e
def restrict(a,rows,cols=None):
 x,e=a;v=x[rows]
 if cols is not None:v=v[:,cols]
 return v,e
def relu(a):return np.maximum(a[0],0),a[1]
A0=mat(W['W0'][:,:64,:]);X0=mat(W['W0'][:,64:,:]);X=(-np.ones((N,1))*.5,Q(0));C=(c,Q(0))
pc=add(mul(A0,C),mul(X0,X));pa=A0;pre=[(pc,pa)];sels=[pc[0].ravel()>0];cv=mask(pc,sels[0]);av=mask(pa,sels[0])
M=[None]+[mat(W[f'W{i}']) for i in range(1,5)]
for k in [1,3]:
 p1=mul(M[k],cv);a1=mul(M[k],av);pre.append((p1,a1))
 s1=p1[0].ravel()>0
 if k==3:amb=np.abs(p1[0].ravel())<1e-8;s1[amb]=False
 sels.append(s1);p2=add(mul(M[k+1],mask(p1,s1)),cv);a2=add(mul(M[k+1],mask(a1,s1)),av);pre.append((p2,a2))
 s2=p2[0].ravel()>0;sels.append(s2);cv=mask(p2,s2);av=mask(a2,s2)
A=av;A[0].eliminate_zeros()
# Verify finite translation context for all masks, including ambiguous selections.
maskdepth=-1
for s in sels+[amb]:
 s=s.reshape(N,64);indices=np.flatnonzero(np.any(s!=s[N//2],axis=1))
 if len(indices):maskdepth=max(maskdepth,max(min(j,N-1-j) for j in indices))
assert maskdepth<20,(maskdepth,'mask depth')
assert N>2*(20+5*K)
ampc,ampa=pre[3];amb_center=norm(ampc[0][amb])+ampc[1];amb_sens=n(restrict(ampa,amb));amb_gain=n(restrict(M[4],slice(None),amb))
residual=norm(cv[0]-c)+cv[1]+u*(norm(cv[0])+norm(c))+tiny
print('residual',float(residual),'A initial norm error',float(A[1]),'amb gain',float(amb_gain),'maskdepth',maskdepth,flush=True)
# Exact head center enclosure and envelope Lipschitz.
head=C;h_gain=Q(1)
for k in (5,6,7):
 H=mat(W[f'W{k}']);h_gain*=n(H);head=mul(H,head)
 if k<7:head=relu(head)
h=head[0].reshape(N,2);hm=min(Q(float(v[0]))-Q(float(v[1])) for v in h)-2*head[1]
active=np.flatnonzero(sels[-1]);J=restrict(A,active,active);M1=restrict(A,active)
# Approx full A^k (zero inactive rows omitted). Local residual in sequential recurrence.
P1=M1[0];pn=[Q(1),norm(P1)];err=[Q(0),A[1]];rr=[Q(0),A[1]]
pows=[Q(1),pn[1]+err[1]];j_norm=norm(J[0]);rows=[]
for k in range(1,K+1):
 if k>1:
  prev=pn[-1];P1=(J[0]@P1).tocsr();P1.eliminate_zeros()
  pn.append(norm(P1));local=A[1]*prev+gamma(2*J[0].shape[1]+2)*j_norm*prev+tiny*J[0].shape[1]*D;rr.append(local)
  err.append(sum((pn[k-i]+err[k-i])*rr[i] for i in range(1,k+1)))
  pows.append(pn[k]+err[k])
 r=dict(k=k,approx_norm=float(pn[k]),error=float(err[k]),proved_norm=float(pows[k]),exact_norm=str(pows[k]),nnz=P1.nnz)
 rows.append(r);print(r['k'],r['proved_norm'],r['error'],flush=True)
win=None;attempt=[]
for r in [Q(1,10**j) for j in range(12,4,-1)]:
 for fac in (16,32,64,128):
  R=r*fac;extra=amb_gain*(amb_center+amb_sens*R);maskmargin=[]
  for j,(pc,pa) in enumerate(pre):
   keep=~amb if j==3 else np.ones(len(sels[j]),bool)
   signed=pc[0].ravel()*(2*sels[j].astype(int)-1)
   mg=Q(float(signed[keep].min()))-pc[1]-n(pa)*R-(extra if j==4 else 0)
   maskmargin.append(mg)
  if min(maskmargin)<=0 or hm-2*h_gain*R<=0:continue
  for eps in (Q('1e-10'),Q('1e-11'),Q(0)):
   er=residual+extra+eps;bb=[pows[t]*r+er*sum(pows[:t]) for t in range(1,K+1)]
   attempt.append([float(r),fac,float(eps),float(bb[-1]),float(max(bb))])
   if max(bb)<=R and bb[-1]<=r:
    win=dict(r=str(r),R=str(R),epsilon=str(eps),return_bound=str(bb[-1]),max_transient=str(max(bb)),min_mask_margin=str(min(maskmargin)),head_margin=str(hm-2*h_gain*R));break
  if win:break
 if win:break
out=dict(scope='all-zero L>=161 tiled boundary64 and constant bulk, conditional persistence not native entry',N=N,B=B,K=K,maskdepth=int(maskdepth),norms=rows,one_step_residual=str(residual),amb_center=str(amb_center),amb_sensitivity=str(amb_sens),amb_gain=str(amb_gain),center_head_margin=str(hm),head_gain=str(h_gain),attempts=attempt,certificate=win)
(P/'certificate.json').write_text(json.dumps(out,indent=2)+'\n');np.save(P/'tiled_center.npy',c.reshape(N,64))
print('RESULT',None if win is None else {k:float(Q(v)) for k,v in win.items()},flush=True)
