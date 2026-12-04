from pathlib import Path
import numpy as np,scipy.sparse as sp,sys,time,json
P=Path(__file__).resolve().parent;d=np.load(P/'probe_states.npz');W=np.load(P/'weights.npz')
N=203;B=64;D=N*64
# Position-major, weight stored[out,in,k].
def mat(w):
 C1,C0,_=w.shape;rows=[];cols=[];v=[]
 for k in range(3):
  i=np.arange(N);j=i+k-1;ok=(j>=0)&(j<N);i=i[ok];j=j[ok]
  ri=np.arange(C1);ci=np.arange(C0);ww=w[:,:,k].ravel()
  rows.append(np.broadcast_to(i[:,None,None]*C1+ri[None,:,None],(len(i),C1,C0)).ravel());cols.append(np.broadcast_to(j[:,None,None]*C0+ci[None,None,:],(len(i),C1,C0)).ravel());v.append(np.tile(ww,len(i)))
 a=sp.csr_matrix((np.concatenate(v),(np.concatenate(rows),np.concatenate(cols))),shape=(N*C1,N*C0));a.eliminate_zeros();return a
h=d['w512t256'][0].T;c=np.concatenate([h[:B],np.tile(h[256],(N-2*B,1)),h[-B:]]).reshape(-1)
A=mat(W['W0'][:,:64,:]);b=mat(W['W0'][:,64:,:])@(-np.ones(N)*.5)
C=A@c+b;ms=[C.copy()];sel=C>0;P1=sp.diags(sel.astype(float))@A;v=np.maximum(C,0)
for i in (1,3):
 M1=mat(W[f'W{i}']);M2=mat(W[f'W{i+1}'])
 c1=M1@v;ms.append(c1);sel1=c1>0
 if i==3:sel1[np.abs(c1)<1e-8]=0
 P2=sp.diags(sel1.astype(float))@(M1@P1);c2=M2@(c1*sel1)+v;ms.append(c2);sel2=c2>0
 P1=sp.diags(sel2.astype(float))@(M2@P2+P1);v=c2*sel2
A=P1;A.eliminate_zeros()
print('residual',np.max(abs(v-c)), 'nnz',A.nnz,flush=True)
# Restrict power after first step to active state columns but include original full-column norm.
active=np.flatnonzero(sel2);Q=A[active,:];J=Q[:,active];M=Q
rows=[]
for k in range(1,17):
 matnorm=np.asarray(abs(M).sum(axis=1)).ravel();r=dict(k=k,inf=float(matnorm.max()),nnz=M.nnz)
 print(r,flush=True);rows.append(r)
 if k<16:M=(J@M).tocsr();M.eliminate_zeros()
(P/'sparse_probe.json').write_text(json.dumps(rows,indent=2)+'\n')
