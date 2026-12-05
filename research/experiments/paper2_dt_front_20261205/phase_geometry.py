from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parent;d=np.load(P/'windows.npz');v=d['states'];f=d['front'];t=np.arange(len(f))+128;keep=f+51+5*t+1<4096
v=v[keep];t=t[keep]
ref=v[0,:,3:-3];aligned=[];sh=[]
for x in v:
 rows=[x[:,3+j:98+j] for j in range(-3,4)];errs=[np.linalg.norm(r-ref) for r in rows];j=int(np.argmin(errs));aligned.append(rows[j].ravel());sh.append(j-3)
a=np.array(aligned);tr=a[:256];te=a[256:];mu=tr.mean(0);A=tr-mu
# Economical dual PCA, verify reconstruction on heldout samples.
U,s,V=np.linalg.svd(A,full_matrices=False)
rows=[]
for k in (1,2,4,8,16,32,64,128):
 b=(te-mu)@V[:k].T@V[:k]+mu;r=np.max(abs(te-b),axis=1)
 rows.append(dict(rank=k,max=float(r.max()),median=float(np.median(r)),min=float(r.min()),explained=float(np.sum(s[:k]**2)/np.sum(s**2))))
# nearest template in L∞, direct comparison with adaptive +/-3 integer shift.
nn=[]
for x in te:nn.append(float(np.max(abs(tr-x),axis=1).min()))
out=dict(ntrain=len(tr),ntest=len(te),rows=rows,near_max=max(nn),near_median=float(np.median(nn)),near_min=min(nn),shifts=sh)
(P/'phase_geometry.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k!='shifts'})
