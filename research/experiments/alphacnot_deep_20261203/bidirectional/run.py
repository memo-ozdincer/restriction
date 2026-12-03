import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,itertools,json,hashlib,time,gzip
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'symmetry'));from run import b,ROOT,N,G,ACT,AI,D,PERMS,pack,mat,state,moves,conj,verify,forward
# Row bit-transpose permutations on packed matrices.
def transpose(x):
 x=np.asarray(x,dtype=np.uint32);z=np.zeros_like(x)
 for i in range(N):
  for j in range(N):z|=((x>>(N*i+j))&1)<<(N*j+i)
 return z

def dualmove(x,aa):return transpose(moves(transpose(x))[np.arange(len(x)),aa])
def sample_bank(gold):
 rng=np.random.default_rng(2026120303);out=[];seen=set(map(int,gold));attempts=0
 # Explicitly exclude all Gold conjugates (inversion/transpose too via separate imported algebraic functions).
 from duality import trans
 seen.update(int(conj([trans(int(s),k)],p)[0]) for s in gold for k in range(4) for p in PERMS)
 while len(out)<128:
  attempts+=1;s=np.uint32(ROOT);a=rng.integers(G,size=25)
  for c in a:s=moves([s])[0,c]
  if int(s)==ROOT or int(s) in seen:continue
  seen.add(int(s));out.append(dict(state=int(s),scramble=a.tolist()))
 return out,attempts
class Memo:
 def __init__(self,w):self.w=w;self.p={};self.v={};self.pc=0;self.vc=0
 def get(self,x,head='pi'):
  x=np.asarray(x,np.uint32);c=self.p if head=='pi' else self.v;todo=np.array([v for v in np.unique(x) if int(v) not in c],np.uint32)
  if len(todo):
   y=forward(self.w[head],todo);c.update(zip(map(int,todo),y));
   if head=='pi':self.pc+=len(todo)
   else:self.vc+=len(todo)
  return np.array([c[int(v)] for v in x])
def prob(x):
 z=x.astype(float);z=np.exp(z-z.max(1,keepdims=True));return z/z.sum(1,keepdims=True)
def rollout(w,roots,method,reps,seed,network):
 rng=np.random.default_rng(seed);roots=np.repeat(np.array(roots,np.uint32),reps);cur=roots.copy();seqL=[[] for _ in cur];seqR=[[] for _ in cur];raw=[[] for _ in cur];seen=[set() for _ in cur];status=['active']*len(cur);logicalp=logicalv=0
 for tick in range(64):
  ids=[]
  for i,s in enumerate(cur):
   if status[i]!='active':continue
   if s==ROOT:status[i]='solved';continue
   if method!='random' and int(s) in seen[i]:status[i]='cycle';continue
   seen[i].add(int(s));ids.append(i)
  if not ids:break
  x=cur[ids];tx=transpose(x);pa=pb=None
  if method!='col':pa=prob(network.get(x));logicalp+=len(x)
  if method!='row':pb=prob(network.get(tx));logicalp+=len(x)
  a=np.zeros(len(x),int) if pa is None else pa.argmax(1);c=np.zeros(len(x),int) if pb is None else pb.argmax(1)
  left=moves(x)[np.arange(len(x)),a];right=dualmove(x,c)
  if method=='row':choose=np.zeros(len(x),bool)
  elif method=='col':choose=np.ones(len(x),bool)
  elif method=='random':choose=rng.random(len(x))<.5
  elif method=='confidence':choose=pb.max(1)>pa.max(1)
  elif method=='entropy':choose=-(pb*np.log(np.maximum(pb,1e-300))).sum(1)<-(pa*np.log(np.maximum(pa,1e-300))).sum(1)
  elif method=='value':
   va=network.get(left,'V')[:,0];vb=network.get(transpose(right),'V')[:,0];logicalv+=2*len(x);choose=vb>va
  elif method=='crossvalue':
   va=(network.get(left,'V')[:,0]+network.get(transpose(left),'V')[:,0])/2;vb=(network.get(right,'V')[:,0]+network.get(transpose(right),'V')[:,0])/2;logicalv+=4*len(x);choose=vb>va
  else:raise ValueError(method)
  for j,i in enumerate(ids):
   z=int(c[j] if choose[j] else a[j]);si,ti=ACT[z];actual=AI[(ti,si)] if choose[j] else z
   if choose[j]:seqR[i].append(actual)
   else:seqL[i].append(actual)
   raw[i].append(dict(state=state(x[j]),side='right' if choose[j] else 'left',policy_gate=list(ACT[z]),p=float(pb[j,z] if choose[j] else pa[j,z]),distance=int(D[x[j]])))
  cur[ids]=np.where(choose,right,left)
 out=[]
 for i,s in enumerate(roots):
  if status[i]=='active':status[i]='solved' if cur[i]==ROOT else 'timeout'
  seq=seqL[i]+seqR[i][::-1];ok=status[i]=='solved'
  if ok:assert verify(s,seq),(state(s),seq,raw[i]);assert len(seq)>=D[s]
  out.append(dict(index=i//reps,rep=i%reps,state=state(s),distance=int(D[s]),status=status[i],length=len(seq) if ok else -1,sequence=seq,raw=raw[i]))
 return out,dict(logical_policy=logicalp,logical_value=logicalv)
def main():
 t=time.time();gold=[pack(np.load(b.R/f'Gold Matrices/Card_5/matrix_{i:03}.npy',allow_pickle=False)) for i in range(100)];fresh,attempts=sample_bank(gold);roots=gold+[r['state'] for r in fresh];allr={};summ={}
 for mode in ('mix','inf'):
  w,meta=b.read_checkpoint(b.R/f'trained_models/Card_5/identity-{mode}/alphacnot_5ALL_id.pkl',5);m=Memo(w);rs={};sm={}
  for method in ('row','col','confidence','entropy','value','crossvalue','random'):
   reps=16 if method=='random' else 1;out,c=rollout(w,roots,method,reps,2026120304,m);rs[method]=dict(rows=out,calls=c);q=np.array([[r['length'] if r['length']>=0 else 100 for r in out[i*reps:(i+1)*reps]] for i in range(len(roots))]);dd=D[roots].astype(int);z={}
   for name,sl in [('gold',slice(0,100)),('fresh',slice(100,None))]:z[name]=dict(n=len(dd[sl]),sample_opt=float((q[sl]==dd[sl,None]).mean()),best_opt=int((q[sl].min(1)==dd[sl]).sum()),mean_best_gap=float((q[sl].min(1)-dd[sl]).mean()),all_failed=int((q[sl].min(1)==100).sum()))
   sm[method]=dict(calls=c,**z);print(mode,method,sm[method],flush=True)
  dd=D[roots].astype(int);q=np.minimum([r['length'] if r['length']>=0 else 100 for r in rs['row']['rows']],[r['length'] if r['length']>=0 else 100 for r in rs['col']['rows']]);sm['best_row_col']=dict(gold=int((q[:100]==dd[:100]).sum()),fresh=int((q[100:]==dd[100:]).sum()));summ[mode]=dict(meta=meta,unique_policy=m.pc,unique_value=m.vc,results=sm);allr[mode]=rs
 (P/'summary.json').write_text(json.dumps(dict(wall_seconds=time.time()-t,fresh_attempts=attempts,models=summ),indent=2))
 with gzip.GzipFile(P/'raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(gold=gold,fresh=fresh,models=allr),separators=(',',':')).encode())
if __name__=='__main__':main()
