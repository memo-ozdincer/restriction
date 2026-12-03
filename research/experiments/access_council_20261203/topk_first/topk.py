"""Deterministic Cartesian k-best complete categorical outcomes (no target input)."""
import heapq,numpy as np
def enumerate_top(logits,k=128):
 n=logits.shape[0];order=np.argsort(-logits,axis=1,kind='stable');s=np.take_along_axis(logits.astype(float),order,axis=1)
 start=(0,)*n
 def score(x):return -sum(s[i,a] for i,a in enumerate(x))
 heap=[(score(start),start)];seen={start};push=1
 for _ in range(k):
  if not heap:break
  _,q=heapq.heappop(heap)
  a=np.array([order[i,r] for i,r in enumerate(q)],np.int64)
  yield a,push
  for i in range(n):
   if q[i]+1==n:continue
   u=tuple(q[j]+(i==j) for j in range(n))
   if u not in seen:seen.add(u);heapq.heappush(heap,(score(u),u));push+=1
def run(logits,y,G=128):
 B,N,_=logits.shape;ac=np.full((B,G,N),-1,np.int64);rw=np.zeros((B,G),np.uint8);ln=np.zeros(B,np.uint16);push=0
 for i in range(B):
  for j,(a,p) in enumerate(enumerate_top(logits[i],G)):
   ac[i,j]=a;ln[i]=j+1;rw[i,j]=int(np.array_equal(a,y[i]))
   if rw[i,j]:break
  push+=p
 return ac,rw,ln,push
