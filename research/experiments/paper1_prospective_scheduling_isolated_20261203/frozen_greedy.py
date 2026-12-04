import numpy as np
import alpha_access as base

def greedy(w,mats,A):
 cur=mats.copy();B=len(cur);n=cur.shape[1];seq=[[] for _ in cur];seen=[set() for _ in cur];status=['active']*B;memo={};logical=0;unique=0;I=np.eye(n,dtype=np.uint8)
 for tick in range(100):
  ids=[];keys=[]
  for i,x in enumerate(cur):
   if status[i]!='active':continue
   if np.array_equal(x,I):status[i]='solved';continue
   k=np.packbits(x.ravel(),bitorder='little').tobytes()
   if k in seen[i]:status[i]='cycle';continue
   seen[i].add(k);ids.append(i);keys.append(k)
  if not ids:break
  missing={k:cur[i] for i,k in zip(ids,keys) if k not in memo};ms=list(missing);logical+=len(ids);unique+=len(ms)
  for t in range(0,len(ms),1024):
   take=ms[t:t+1024];x=np.array([missing[k] for k in take]);logit=base.forward(w,x.reshape(len(x),-1).astype('f'));memo.update(zip(take,logit.argmax(1).tolist()))
  for i,k in zip(ids,keys):a=memo[k];u,v=A[a];cur[i,v]^=cur[i,u];seq[i].append(int(a))
 for i,x in enumerate(cur):
  if status[i]=='active':status[i]='solved' if np.array_equal(x,I) else 'timeout'
 return seq,status,logical,unique

