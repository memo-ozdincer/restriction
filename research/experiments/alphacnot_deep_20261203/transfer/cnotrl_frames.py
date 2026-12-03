from cnotrl import *
import itertools
rows=json.load(open(P/'cnotrl.json'))['full8-exact-GL3']['rows'];roots=[x['state'] for x in rows];dist={x['state']:x['distance'] for x in rows};rng=np.random.default_rng(201820)
frames=list(itertools.product(itertools.permutations(range(3)),[False,True],[False,True]))
def matrix(s):return np.array([[(s>>(8*i+j))&1 for j in range(8)] for i in range(8)],np.uint8)
def pack(A):return sum(int(A[i,j])<<(8*i+j) for i in range(8) for j in range(8))
def inv(A):
 A=np.concatenate((A.copy(),np.eye(8,dtype=np.uint8)),1)
 for i in range(8):
  j=i+int(np.where(A[i:,i])[0][0]);A[[i,j]]=A[[j,i]]
  for k in range(8):
   if k!=i and A[k,i]:A[k]^=A[i]
 assert np.array_equal(A[:,:8],np.eye(8,dtype=np.uint8));return A[:,8:]
def transform(s,frame):
 p,b,t=frame;A=matrix(s)
 if b:A=inv(A)
 if t:A=A.T
 idx=list(p)+list(range(3,8));return pack(A[np.ix_(idx,idx)])
def untransform(seq,frame):
 p,b,t=frame;idx=list(p)+list(range(3,8));seq=[(idx[i],idx[j]) for i,j in seq]
 if t:seq=[(j,i) for i,j in seq]
 if b!=t:seq=seq[::-1]
 return seq
ACTN=np.asarray(ACT);out={}
for mode in ('frame_greedy','frame_sample','native_sample'):
 frameuse=frames if mode!='native_sample' else [frames[0]]*24
 start=np.array([transform(s,f) for s in roots for f in frameuse],np.uint64);s=start.copy();length=np.zeros(len(s),int);done=s==I;seq=[[] for _ in s]
 for tick in range(64):
  ids=np.where(~done)[0]
  if not len(ids):break
  z=forward(s[ids]);p=prob(z,1)
  a=p.argmax(1) if mode=='frame_greedy' else (rng.random(len(ids))[:,None]>p.cumsum(1)).sum(1).clip(0,55)
  co,ta=ACTN[a].T;co=co.astype(np.uint64);ta=ta.astype(np.uint64);s[ids]^=((s[ids]>>(8*co))&255)<<(8*ta);length[ids]+=1;done[ids]=s[ids]==I
  for k,aa in zip(ids,a):seq[k].append(ACT[aa])
 records=[]
 for i,r in enumerate(roots):
  candidates=[]
  for j,f in enumerate(frameuse):
   k=i*24+j
   if done[k]:
    u=untransform(seq[k],f);verify(r,u);assert len(u)>=dist[r];candidates.append(dict(frame=list(f),actions=u,length=len(u),frame_state=int(start[k])))
  best=min(candidates,key=lambda c:c['length'],default=None)
  records.append(dict(state=r,exact=dist[r],solved=len(candidates),optimal=sum(c['length']==dist[r] for c in candidates),best=best))
 out[mode]=dict(roots_solved=sum(r['solved']>0 for r in records),roots_optimal=sum(r['optimal']>0 for r in records),mean_excess_success=float(np.mean([r['best']['length']-r['exact'] for r in records if r['best']])),rows=records)
 print(mode,{k:v for k,v in out[mode].items() if k!='rows'},flush=True)
(P/'cnotrl_frames.json').write_text(json.dumps(out,indent=2))
