"""Conditional localized right-halfline persistence with exact-real native recurrence.
Center is anchored to homogeneous native b(t), enclosed by prior bulk certificate.
Exact center and preactivation arrays: Python integers, sparse derivative products
carry outward binary64 error bounds, weighted operator lambda=3/2."""
from pathlib import Path
import numpy as np, scipy.sparse as sp, json,time
from fractions import Fraction as Q
P=Path(__file__).resolve().parent;W=np.load(P.parent/'paper2_dt_window_20261203/weights.npz')
N=96;H=64;D=N*H;K=4;B=48;lam=Q(3,2);rb=Q('1.6e-11'); tiny=Q(1,2**1000);u=Q(1,2**53)
bulk=np.load(P.parent/'paper2_dt_window_20261203/bulk_center.npy').ravel()
s=np.array([float(lam**i) for i in range(N-1,-1,-1)])
def up(x):return Q(-((-x.numerator*(1<<80))//x.denominator),1<<80)
def gamma(n):
 assert n*u<1;return n*u/(1-n*u)
def norm(a):
 if sp.issparse(a):ss=np.asarray(abs(a).sum(axis=1)).ravel()
 else:ss=np.abs(a).sum(axis=1)
 return up((Q(float(ss.max(initial=0)))+tiny*a.shape[1])/(1-gamma(2*a.shape[1]+2)))
def n(a):return norm(a[0])+a[1]
def mat(w,weighted):
 C1,C0,_=w.shape;rows=[];cols=[];vs=[]
 for k in range(3):
  i=np.arange(N);j=i+k-1;ok=(j>=0)&(j<N);i=i[ok];j=j[ok];ri=np.arange(C1);ci=np.arange(C0)
  fac=float(lam**(k-1)) if weighted else 1.
  ww=(w[:,:,k]*fac).ravel()
  rows.append(np.broadcast_to(i[:,None,None]*C1+ri[None,:,None],(len(i),C1,C0)).ravel());cols.append(np.broadcast_to(j[:,None,None]*C0+ci[None,None,:],(len(i),C1,C0)).ravel());vs.append(np.tile(ww,len(i)))
 a=sp.csr_matrix((np.concatenate(vs),(np.concatenate(rows),np.concatenate(cols))),shape=(N*C1,N*C0));a.eliminate_zeros()
 # each weight scaling by rounded rational then scalar product; underflow guard
 return a,up(gamma(4)*norm(a)+tiny*a.shape[1]) if weighted else Q(0)
def mul(a,b):
 x,e=a;y,f=b;nx=norm(x);ny=norm(y);m=x@y;m.eliminate_zeros()
 terms=int(np.diff(x.indptr).max())
 return m,up(e*ny+nx*f+e*f+gamma(2*terms+2)*nx*ny+tiny*x.shape[1]*y.shape[1])
def add(a,b):
 x,e=a;y,f=b
 return x+y,up(e+f+u*(norm(x)+norm(y))+tiny*x.shape[1])
def mask(a,s):return sp.diags(s.ravel().astype(float))@a[0],a[1]
def restrict(a,rows,cols=None):
 x,e=a;v=x[rows]
 if cols is not None:v=v[:,cols]
 return v,e
def dyadic(a):
 f=[float(v).as_integer_ratio() for v in a.ravel()];p=max(den.bit_length()-1 for _,den in f)
 return np.array([num<<(p-(den.bit_length()-1)) for num,den in f],dtype=object).reshape(a.shape),p
def exadd(a,b):
 x,p=a;y,q=b;r=max(p,q)
 return (x<<(r-p))+(y<<(r-q)),r
def exneg(a):return -a[0],a[1]
def exconv(w,a,g):
 ww,p=dyadic(w);x,q=a;z,r=g;assert q==r
 y=x@ww[:,:,1].T;y[1:]+=x[:-1]@ww[:,:,0].T;y[:-1]+=x[1:]@ww[:,:,2].T;y[0]+=(z@ww[:,:,0].T).ravel()
 base=z@(ww.sum(2)).T
 return (y,p+q),(base,p+q)
def exnorm(a,weighted=False):
 x,p=a;v=np.max(abs(x),axis=1)
 if weighted:return max(Q(int(z),1<<p)*lam**(N-1-i) for i,z in enumerate(v))
 return Q(max(v),1<<p)
def exsel(a,m):return a[0]*m,a[1]
def concatenate(a,b):
 x,p=a;y,q=b;r=max(p,q)
 return np.concatenate((x<<(r-p),y<<(r-q)),axis=1),r
def tile(b):return np.tile(b[0],(N,1)),b[1]
def steps_exact(d,masks=None):
 b=dyadic(bulk[None]);h=exadd(tile(b),dyadic(d));# equal denominator for ghost and state
 b=(b[0]<<(h[1]-b[1]),h[1])
 x=dyadic(-.5*np.ones((N,1)));xb=dyadic(np.array([[-.5]]))
 h=concatenate(h,x);b=concatenate(b,xb)
 a,z=exconv(W['W0'],h,b);pre=[a];pb=[z]
 if masks is None:masks=[a[0]>0]
 a=exsel(a,masks[0]);z=exsel(z,masks[0][0:1])
 for k in (1,3):
  c,q=exconv(W[f'W{k}'],a,z);pre.append(c);pb.append(q)
  if len(masks)<=k:
   m=c[0]>0
   if k==3:
    amb=np.array([[Q(abs(int(v)),1<<c[1])<Q('1e-8') for v in row] for row in c[0]])
    m[amb]=False
   masks.append(m)
  e=exsel(c,masks[k]);f=exsel(q,masks[k][0:1])
  g,r=exconv(W[f'W{k+1}'],e,f);g=exadd(g,a);r=exadd(r,z);pre.append(g);pb.append(r)
  if len(masks)<=k+1:masks.append(g[0]>0)
  a=exsel(g,masks[k+1]);z=exsel(r,masks[k+1][0:1])
 return exadd(a,exneg(tile(z))),pre,pb,masks
def matrices(m,weighted):
 A=mat(W['W0'][:,:64,:],weighted);preA=[A];A=mask(A,m[0]);MM=[None]+[mat(W[f'W{k}'],weighted) for k in range(1,5)]
 for k in (1,3):
  C=mul(MM[k],A);preA.append(C);V=mul(MM[k+1],mask(C,m[k]));V=add(V,A);preA.append(V);A=mask(V,m[k+1])
 return A,preA,MM
# Candidate generation is separate from serialized proof replay.
import sys
replay='--replay' in sys.argv
if replay:
 d=np.load(P/'right_offset_center.npy');mf=np.load(P/'right_masks.npz');m=[mf[f'm{k}'] for k in range(5)]
else:
 d0=np.load(P/'right_long_states.npz')['states'][4].T[-N:]-bulk
 d0[:-B]=0
 _,_,_,m=steps_exact(d0,None)
 A,_,_=matrices(m,True)
 f,_,_,_=steps_exact(np.zeros_like(d0),m)
 fval=np.asarray(f[0],float)*2.**(-f[1]);v=(fval*s[:,None]).ravel()
 a=A[0];c=np.zeros(D)
 for _ in range(128):c=a@c+v
 d=c.reshape(N,H)/s[:,None];d[:-B]=0
 np.save(P/'right_offset_center.npy',d)
 np.savez(P/'right_masks.npz',**{f'm{k}':v for k,v in enumerate(m)})
assert np.all(d[:-B]==0)
res,pre,pb,m=steps_exact(d,m)
res=exadd(res,exneg(dyadic(d)));eps0=exnorm(res,True)
# exact dyadic preactivation signs; mark fourth layer ambiguous only where omitted by nominal mask at previous center and near zero at new center
amb=np.array([[Q(abs(int(v)),1<<pre[3][1])<Q('1e-8') for v in row] for row in pre[3][0]])
assert not np.any(m[3]&amb)
assert all(not np.any((a[0]>0)!=mask0) for k,(a,mask0) in enumerate(zip(pre,m)) if k!=3)
assert not np.any(((pre[3][0]>0)!=m[3])&~amb)
maskdepth=0
for mask0 in m+[amb]:
 ii=np.flatnonzero(np.any(mask0!=mask0[0],axis=1))
 if len(ii):maskdepth=max(maskdepth,int((N-1-ii).max()))
print('nominal exact weighted residual',float(eps0),'mask depth',maskdepth,flush=True)
assert maskdepth+5*K<N-1 and B+5<N
# Bound weighted matrix powers using only right/bulk row contexts, never artificial-left rows.
A,preA,MM=matrices(m,True);AU,preU,MMU=matrices(m,False)
active=np.flatnonzero(m[-1].ravel());J=restrict(A,active,active);M1=restrict(A,active)
P1=M1[0];pn=[Q(1),norm(P1)];err=[Q(0),A[1]];rr=[Q(0),A[1]]
bounds=[Q(1)];allbounds=[Q(1)]
for k in range(1,K+1):
 if k>1:
  prev=pn[-1];P1=(J[0]@P1).tocsr();P1.eliminate_zeros();pn.append(norm(P1));terms=int(np.diff(J[0].indptr).max())
  local=up(A[1]*prev+gamma(2*terms+2)*norm(J[0])*prev+tiny*J[0].shape[1]*D);rr.append(local)
  err.append(up(sum((pn[k-i]+err[k-i])*rr[i] for i in range(1,k+1))))
 keep=active//H>=5*k
 bounds.append(norm(P1[keep])+err[k]);allbounds.append(pn[k]+err[k])
print('weighted tight powers',[float(x) for x in bounds],flush=True)
# Matched exact nominal unweighted power comparator, with lower and upper
# bounds derived from a representative row context, not empirical spectra.
unJ=restrict(AU,active,active);unM=restrict(AU,active);P2=unM[0]
pn2=[Q(1),norm(P2)];ee2=[Q(0),AU[1]];rr2=[Q(0),AU[1]];ordinary=[]
for k in range(1,K+1):
 if k>1:
  prev=pn2[-1];P2=(unJ[0]@P2).tocsr();P2.eliminate_zeros();pn2.append(norm(P2))
  terms=int(np.diff(unJ[0].indptr).max())
  local=up(AU[1]*prev+gamma(2*terms+2)*norm(unJ[0])*prev+tiny*unJ[0].shape[1]*D);rr2.append(local)
  ee2.append(up(sum((pn2[k-i]+ee2[k-i])*rr2[i] for i in range(1,k+1))))
 keep=active//H>=5*k;mat0=P2[keep];mmax=Q(float(np.asarray(abs(mat0).sum(axis=1)).ravel().max()))
 low=(mmax-tiny*mat0.shape[1])/(1+gamma(2*mat0.shape[1]+2))-ee2[k]
 high=norm(mat0)+ee2[k]
 ordinary.append(dict(k=k,lower=str(low),upper=str(high),approx_lower=float(low),approx_upper=float(high)))
print('ordinary matched nominal bounds',[(q['k'],q['approx_lower'],q['approx_upper']) for q in ordinary],flush=True)

# Uniform bulk variation affects nominal difference only where masks/padding differ,
# support depth <= maskdepth+5. Both maps' unweighted norms bounded by same tile derivative,
# including homogeneous interior row sums.
bulk_gain=2*n(AU)*lam**(maskdepth+5)
# For p3 omission: decompose Q_R (v_R-v_H)+(Q_R uniform-Q_H)v_H, with
# v_R/H positive omitted ReLUs only. Far from boundary masks match along pre3 cone;
# there the p3 difference is a linear map of localized h-b, not uniform b.
# Near rows bound absolute omitted activation separately; support depth maskdepth+4.
far=np.flatnonzero((amb & (np.arange(N)[:,None]< N-1-maskdepth-4)).ravel());near=amb & (np.arange(N)[:,None]>=N-1-maskdepth-4)
far_gain=n(restrict(preA[3],far)) if len(far) else Q(0)
near_sens=n(restrict(preA[3],np.flatnonzero(near.ravel()))) if near.any() else Q(0)
near_un=n(restrict(preU[3],np.flatnonzero(near.ravel()))) if near.any() else Q(0)
# If a bulk ambiguous channel is nonambiguous locally, subtract v_H even though v_R=0.
bulk_amb=amb[0];bamb=np.flatnonzero(bulk_amb)
bamb_gain=n(restrict(preU[3],np.flatnonzero(np.tile(bulk_amb,(N,1)).ravel())))
bamb_center=max((Q(abs(int(v)),1<<pb[3][1]) for v in pb[3][0][0,bulk_amb]),default=Q(0))
near_center=max((Q(abs(int(pre[3][0][i,j])),1<<pre[3][1])*lam**int(N-1-i) for i,j in zip(*np.where(near))),default=Q(0))
# Difference after last convolution: far v_R-v_H supported only in bulk-ambiguous channels;
# use full convolution norm (safe even in near set).
gain4=n(MM[4]);gain4u=n(MMU[4])
# Final ReLU mask differences and zero right padding cause localized row-sum differences in
# final conv, support depth <= maskdepth+1.
vH_bound=bamb_center+bamb_gain*rb
head=[mat(W[f'W{k}'],False) for k in (5,6,7)]
head_lip=n(head[0])*n(head[1])*n(head[2])
# exact head on center h=b0+d (actual, not nominal); right ghost uses homogeneous stages.
b=dyadic(bulk[None]);h=exadd(tile(b),dyadic(d));b=(b[0]<<(h[1]-b[1]),h[1])
for k in (5,6,7):
 h,b=exconv(W[f'W{k}'],h,b)
 if k<7:h=(np.maximum(h[0],0),h[1]);b=(np.maximum(b[0],0),b[1])
margin=min(Q(int(h[0][i,1]-h[0][i,0]),1<<h[1]) for i in (N-2,N-1))
dn=exnorm(dyadic(d),True)
attempts=[];valid=None
for R in map(Q,['1e-5','1e-6','1e-7','1e-8']):
 # sign checks for nonambig masks using unweighted sensitivities, plus
 # actual omitted ReLU gain at final preactivation only.
 abs_amb=max(Q(abs(int(v)),1<<pre[3][1]) for v in pre[3][0][amb])+n(restrict(preU[3],np.flatnonzero(amb.ravel())))*(rb+R)
 ok=True;minm=None
 for k in range(5):
  sel=~amb if k==3 else np.ones_like(m[k],bool)
  low=min(Q(abs(int(v)),1<<pre[k][1]) for v in pre[k][0][sel])
  uncertainty=n(preU[k])*(rb+R)+(gain4u*abs_amb if k==4 else Q(0))
  if low<=uncertainty:ok=False
  minm=low-uncertainty if minm is None else min(minm,low-uncertainty)
 # weighted ambiguity bound near/far
 near_bound=near_center+near_sens*R+(near_un*rb+vH_bound)*lam**(maskdepth+4)
 far_bound=far_gain*(dn+R)
 amb_error=gain4*max(near_bound,far_bound)+2*gain4u*vH_bound*lam**(maskdepth+1)
 eta=eps0+bulk_gain*rb+amb_error
 for f in map(Q,['.1','.05','.01']):
  r=R*f;e=[bounds[k]*r+eta*sum(bounds[:k]) for k in range(1,K+1)]
  mg=margin-2*head_lip*(rb+R)
  attempt=dict(R=str(R),r=str(r),mask_ok=ok,min_mask=float(minm),eta=float(eta),bulk_gain=float(bulk_gain),amb_error=float(amb_error),far_gain=float(far_gain),worst=float(max(e)),end=float(e[-1]),wrong_margin=float(mg))
  attempt['exact']={'min_mask':str(minm),'eta':str(eta),'bulk_gain':str(bulk_gain),'amb_error':str(amb_error),'far_gain':str(far_gain),'worst':str(max(e)),'end':str(e[-1]),'wrong_margin':str(mg)}
  attempts.append(attempt);print({k:v for k,v in attempt.items() if k!='exact'},flush=True)
  if ok and max(e)<R and e[-1]<r and mg>0 and (valid is None or r>Q(valid['r'])):valid=attempt
out=dict(scope='conditional right halfline, localized weighted deviation anchored to exact homogeneous trajectory in certified bulk envelope',lambda_=str(lam),N=N,B=B,K=K,rb=str(rb),weighted_residual=str(eps0),maskdepth=maskdepth,bounds=list(map(str,bounds)),allbounds=list(map(str,allbounds)),attempts=attempts,certificate=valid,ordinary_nominal=ordinary)
(P/('weighted_replay.json' if replay else 'weighted_proof.json')).write_text(json.dumps(out,indent=2)+'\n')
