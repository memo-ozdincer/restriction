import numpy as np,itertools as it,time,json,collections
n=4
pairs=list(it.combinations(range(n),2));pids={e:i for i,e in enumerate(pairs)};K=len(pairs)
def mask(pos): return sum((pos[a]>pos[b])<<i for i,(a,b) in enumerate(pairs))
perms=list(it.permutations(range(n)));pm=np.array([mask(p) for p in perms])
masks=np.arange(1<<K)
D=np.array([[int(a^b).bit_count() for b in masks] for a in masks],dtype='int8')
Dp=D[pm[:,None],pm]
def bit(m,a,c):return ((m>>pids[tuple(sorted((a,c)))])&1)^(a>c)
allowed=[np.array([m for m in masks if all(bit(m,a,c)==bit(m,b,c) for c in range(n) if c not in (a,b))]) for a,b in pairs]
ap=[np.array([i for i,p in enumerate(perms) if abs(p[a]-p[b])==1]) for a,b in pairs]
zero=np.zeros(len(masks),dtype='int8');zp=np.zeros(len(pm),dtype='int8')
def key(a,b):return a.tobytes()+b.tobytes()
visited={key(zero,zp):0};queue=[(zero,zp,-1,-1)];t=time.perf_counter();witness=None;processed=0
for i,(v,w,_,_) in enumerate(queue):
 processed=i+1
 for a,b in zip(range(K),allowed):
  cp=ap[a]
  v_=np.min(D[:,b]+v[None,b],axis=1);w_=np.min(Dp[:,cp]+w[None,cp],axis=1)
  # vectors normalized against shared identity value; compare before normalization
  if not np.array_equal(v_[pm],w_):
   idx=int(np.where(v_[pm]!=w_)[0][0]);seq=[pairs[a]];q=i
   while queue[q][2]>=0:
    _,_,pp,aa=queue[q];seq.append(pairs[aa]);q=pp
   witness=dict(sequence=seq,start_positions=perms[idx],abstract=int(v_[pm[idx]]),true=int(w_[idx]))
   break
  offset=int(v_[0]);v_=(v_-offset).astype('int8');w_=(w_-offset).astype('int8')
  k=key(v_,w_)
  if k not in visited:
   visited[k]=len(queue);queue.append((v_,w_,i,a))
 if witness:break
 if len(queue)>=100000 or time.perf_counter()-t>25:break
out=dict(width=n,processed=processed,states=len(queue),closure=(processed==len(queue) and not witness),witness=witness,seconds=time.perf_counter()-t)
open('finite_closure.json','w').write(json.dumps(out,indent=1)+'\n');print(out)
