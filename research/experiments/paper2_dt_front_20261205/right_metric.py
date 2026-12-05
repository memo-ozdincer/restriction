from pathlib import Path
import numpy as np, scipy.sparse as sp,json,sys
P=Path(__file__).resolve().parent;weights=np.load(P.parent/'paper2_dt_window_20261203/weights.npz')
# nominal finite mask tile, actual right boundary with homogeneous bulk ghost left
D=129;H=64
c=np.load(P/'right_long_states.npz')['states'][-1].T.copy()
bulk=np.load(P.parent/'paper2_dt_window_20261203/bulk_center.npy').ravel()
c[:-32]=bulk
x=np.full((D,1),-.5)
def conv(h,w,g):
 a=np.zeros((len(h),w.shape[0]));a+=h@w[:,:,1].T;a[1:]+=h[:-1]@w[:,:,0].T;a[:-1]+=h[1:]@w[:,:,2].T;a[0]+=g@w[:,:,0].T
 return a
def mat(w):
 C1,C0,_=w.shape;rows=[];cols=[];v=[]
 for k in range(3):
  i=np.arange(D);j=i+k-1;ok=(j>=0)&(j<D);i=i[ok];j=j[ok];ri=np.arange(C1);ci=np.arange(C0)
  rows.append(np.broadcast_to(i[:,None,None]*C1+ri[None,:,None],(len(i),C1,C0)).ravel());cols.append(np.broadcast_to(j[:,None,None]*C0+ci[None,None,:],(len(i),C1,C0)).ravel());v.append(np.tile(w[:,:,k].ravel(),len(i)))
 return sp.csr_matrix((np.concatenate(v),(np.concatenate(rows),np.concatenate(cols))),shape=(D*C1,D*C0))
def layer(v,b,w,A):
 p=conv(v,w,b);bb=b@w.sum(2).T;M=mat(w)@A;return p,bb,M
w=weights['W0'];pre=conv(np.c_[c,x],w,np.r_[bulk,-.5]);pb=np.r_[bulk,-.5]@w.sum(2).T;A=mat(w[:,:64]);pre_list=[pre];v=pre.clip(min=0);b=pb.clip(min=0);A=sp.diags((pre>0).ravel().astype(float))@A
for k in (1,3):
 p,pb,M=layer(v,b,weights[f'W{k}'],A);pre_list.append(p);q=p.clip(min=0);qb=pb.clip(min=0);B=sp.diags((p>0).ravel().astype(float))@M
 r,rb,C=layer(q,qb,weights[f'W{k+1}'],B);r+=v;rb+=b;C+=A;pre_list.append(r)
 v=r.clip(min=0);b=rb.clip(min=0);A=sp.diags((r>0).ravel().astype(float))@C
print('residual',np.max(abs(v-c)), 'bulk err',np.max(abs(b-bulk)))
print('mask mins',[float(np.abs(v).min()) for v in pre_list])
rows=[]
# eliminate inactive rows/columns for cheap local powers
active=np.flatnonzero((pre_list[-1]>0).ravel());J=A[active][:,active].tocsr();M=A[active].tocsr()
for k in range(1,33):
 if k>1:M=J@M
 C=abs(M).tocoo();drow=(D-1)-(active[C.row]//H);dcol=(D-1)-(C.col//H)
 # ignore columns/rows with artificial-left boundary in dependency cone
 keep=active//H>=5*k
 if keep.any():
  r={}
  for l in (.7,.8,.9,.95,1.,1.025,1.05,1.1,1.2,1.3,1.5,2.):
   s=np.bincount(C.row,weights=C.data*l**(drow-dcol),minlength=len(active));r[str(l)]=float(s[keep].max())
  rows.append(dict(k=k,norms=r));print(rows[-1],flush=True)
 else:break
(P/'right_metric.json').write_text(json.dumps(rows,indent=2)+'\n')
