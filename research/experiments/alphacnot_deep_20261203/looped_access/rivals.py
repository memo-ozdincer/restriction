from pathlib import Path
import numpy as np,json,itertools,sys
P=Path(sys.argv[1]);f=P/'ck1600_audit.npz';z=np.load(f,allow_pickle=False);states=z['states'];d=z['d'];T=z['T'];vs=z['vs'];v=z['vbudget'];logits=z['logits'];look=np.full(1<<16,-1,int);look[states]=np.arange(len(states));ix=look[z['holdout']];A=np.array([(i,j) for i in range(4) for j in range(4) if i!=j]);I=np.eye(4,dtype=np.uint8);mat=((states[:,None]>>np.arange(16))&1).reshape(-1,4,4).astype(np.uint8)
def inverse(ma):
 n=len(ma);m=np.concatenate((ma.copy(),np.broadcast_to(I,ma.shape).copy()),2);ids=np.arange(n)
 for c in range(4):
  pick=c+np.argmax(m[:,c:,c],1);assert m[ids,pick,c].all();a=m[:,c].copy();m[:,c]=m[ids,pick];m[ids,pick]=a
  for k in range(4):
   if k!=c:m[:,k]^=m[:,c]*m[:,k,c,None]
 assert np.all(m[:,:,:4]==I)
 return m[:,:,4:]
im=inverse(mat);frame=[]
for x in (mat,im):
 for y in (x,x.transpose(0,2,1)):
  for perm in itertools.permutations(range(4)):
   idx=np.asarray(perm);p=y[:,idx][:,:,idx];s=(p.reshape(-1,16).astype(np.int64)*(1<<np.arange(16))).sum(1);frame.append(look[s])
frame=np.array(frame);assert np.all(d[frame]==d[None,:]);qframe=vs[3,frame,0];qframeall=vs[:4,frame,0].max(0)
# at most one exception, depth menu1..16, hard4d budget at root. Exact DP state with 0/1 exceptional steps and budget.
p=np.exp(logits.astype('d')-logits.max(-1,keepdims=True));p/=p.sum(-1,keepdims=True);B=4*int(d.max());n=len(d);one=np.zeros((n,B+1,2));one[d==0]=1;good=d[T]==d[:,None]-1
for dd in range(1,d.max()+1):
 ids=np.flatnonzero(d==dd);tt=T[ids];g=good[ids]
 for b in range(dd,B+1):
  if b>=4:one[ids,b]=(p[3,ids,:,None]*one[tt,b-4]*g[...,None]).sum(1)
  for L in range(1,min(16,b-dd+1)+1):
   if L==4:continue
   x=(p[L-1,ids]*one[tt,b-L,0]*g).sum(1);one[ids,b,1]=np.maximum(one[ids,b,1],x)
qone=one[np.arange(n),4*d,1];qad=v[np.arange(n),4*d];qnative=vs[3,:,0]
m=dict(native=qnative[ix].mean(),adaptive=qad[ix].mean(),one_exception=qone[ix].mean(),best_frame_fixed4=qframe[:,ix].max(0).mean(),random_frame_fixed4=qframe[:,ix].mean(),best_frame_and_fixed_depth_le4=qframeall[:,ix].max(0).mean(),adaptive_both_controls_low=int(((qad[ix]>.9)&(qone[ix]<.1)&(qframeall[:,ix].max(0)<.1)).sum()))
selected=[]
for root in (55754,55375,49025,5099,12616):
 j=look[root];selected.append(dict(root=root,adaptive=qad[j],native=qnative[j],one_exception=qone[j],best_frame4=qframe[:,j].max(),best_frame_depth_le4=qframeall[:,j].max(),all_fixed_depth=vs[:,j,0].max()))
print(m,selected);(P/'rivals.json').write_text(json.dumps(dict(summary=m,selected=selected),indent=2))
