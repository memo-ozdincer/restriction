from pathlib import Path
import sys,json,time,numpy as np
from itertools import product
P=Path(__file__).resolve().parent;A=P.parent/'paper2_automated_certification_20261203';sys.path.insert(0,str(A));import synthesize as b
from wave import src

def screen(s,K,c):
 p,w=src(s,(1,0),c);S=w['self'];N=w['near'];sp=np.maximum(S,0);sn=np.minimum(S,0);np_=np.maximum(N,0);nn=np.minimum(N,0);H=16
 keys=[()]+[q for k in range(1,K+1) for q in product(range(2),repeat=k)];idx={k:i for i,k in enumerate(keys)};M=len(keys);pairs={k:([] if not k else [k[:-1]] if len(k)<K else [k[:-1],(0,*k[:-1]),(1,*k[:-1])]) for k in keys};off=np.array([(np.array([0,0,1,c]) if not k else np.array([k[-1],1-k[-1],0,0]))@w['obs']+w['bias'] for k in keys]);pre=np.array([idx[p] if p is not None else -1 for k in keys for p in (pairs[k] if k else [None])]);own=np.array([idx[k] for k in keys for p in (pairs[k] if k else [None])]);
 def step(h):
  z=np.stack([h[:,0]@sp+h[:,1]@sn,h[:,1]@sp+h[:,0]@sn],1);v=np.stack([h[:,0]@np_+h[:,1]@nn,h[:,1]@np_+h[:,0]@nn],1);v=v[pre];v[pre<0]=0
  im=np.tanh(z[own]+v+off[own,None,:])+np.array([[[-b.EPS],[b.EPS]]]);l=np.full((M,H),np.inf);u=np.full((M,H),-np.inf);np.minimum.at(l,own,im[:,0]);np.maximum.at(u,own,im[:,1]);return np.stack([l,u],1)
 h=np.zeros((M,2,H));r=[]
 def margin(h,k,y):
  z=w[k]*(1 if y else -1);return h[1:,0]@np.maximum(z,0)+h[1:,1]@np.minimum(z,0)+w[k+'_b'][0]*(1 if y else -1)
 for t in range(1,65):
  h=step(h);a=np.minimum(margin(h,'carry',c),margin(h,'sum',1-c));width=np.max(h[:,1]-h[:,0],1);r.append(dict(t=t,broad=int((width>.3).sum()),correct=int((a>0).sum()),width=float(width.max()),margin=float(a.min())))
  if t in (K,K+1,K+2,16,32,64):print(s,K,c,t,r[-1],flush=True)
 # candidate fixed stationary boxes at t64 all classes if robust correct.
 if r[-1]['margin']>0:
  z=h+np.array([[[-1e-6],[1e-6]]]);z=np.clip(z,-b.R,b.R)
  for i in range(100):
   v=step(z)
   if np.all(v[:,0]>=z[:,0]) and np.all(v[:,1]<=z[:,1]):break
   z=np.clip(np.stack([np.minimum(z[:,0],v[:,0]-1e-6),np.maximum(z[:,1],v[:,1]+1e-6)],1),-b.R,b.R)
  m=float(np.minimum(margin(z,'carry',c),margin(z,'sum',1-c)).min());r.append(dict(closure=i+1,margin=m));print('closure',s,K,c,m,i+1)
 (P/f'mixed-{s}-{K}-{c}.json').write_text(json.dumps(dict(source_sha=b.hashfile(p),K=K,carry=c,stream=s,classes=M,records=r),indent=2)+'\n')
if __name__=='__main__':
 for K in (6,8,10,12):screen(2,K,0)
