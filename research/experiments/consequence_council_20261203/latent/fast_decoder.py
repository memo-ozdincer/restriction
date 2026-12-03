import numpy as np
def residual_margin_fast(x):
 n=len(x);ans=np.full(n,-1,dtype=np.int64)
 if not n:return ans
 order=np.argsort(-x,axis=1,kind='stable');ra=np.ones(n,bool);ca=np.ones(n,bool);top=np.zeros(n,np.int64);sec=np.ones(n,np.int64)
 for k in range(n):
  rr=np.flatnonzero(ra)
  if len(rr)==1:
   ans[rr[0]]=np.flatnonzero(ca)[0];break
  bad=~ca[order[rr,top[rr]]]
  while bad.any():
   top[rr[bad]]+=1;bad=~ca[order[rr,top[rr]]]
  sec[rr]=np.maximum(sec[rr],top[rr]+1);bad=~ca[order[rr,sec[rr]]]
  while bad.any():
   sec[rr[bad]]+=1;bad=~ca[order[rr,sec[rr]]]
  marg=x[rr,order[rr,top[rr]]]-x[rr,order[rr,sec[rr]]];j=rr[marg.argmax()];i=order[j,top[j]]
  ans[j]=i;ra[j]=False;ca[i]=False
 assert (ans>=0).all() and len(np.unique(ans))==n
 return ans
def decode(logits):
 n=len(logits);a=logits.argmax(-1);c=np.bincount(a,minlength=n);rows=np.flatnonzero(c[a]!=1);cols=np.flatnonzero(c!=1);assert len(rows)==len(cols);d=a.copy()
 if len(rows):d[rows]=cols[residual_margin_fast(logits[np.ix_(rows,cols)])]
 assert len(np.unique(d))==n;return d
