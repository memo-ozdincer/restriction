import numpy as np,itertools,collections,json,hashlib,sys
from pathlib import Path
P=Path(__file__).resolve().parent;BASE=P.parents[2]/'standard_discovery_20261203/circuits';sys.path.insert(0,str(BASE));import alpha_access as a
D=np.load(BASE/'alpha_mix_all.npz');rows=D['states'];q=D['p'][:,0];dist=D['dist'];M=(rows[:,:,None]>>np.arange(4)&1).astype(np.uint8);A=list(itertools.permutations(range(4),2));Perm=list(itertools.permutations(range(4)))
def key(m):return sum(int(m[i,j])<<(4*i+j) for i in range(4) for j in range(4))
def inv(m):
 x=m.copy();v=np.eye(4,dtype=np.uint8)
 for c in range(4):
  j=c+np.flatnonzero(x[c:,c])[0];x[[c,j]]=x[[j,c]];v[[c,j]]=v[[j,c]]
  for i in range(4):
   if i!=c and x[i,c]:x[i]^=x[c];v[i]^=v[c]
 return v
def orb(m):
 mi=inv(m);return min(key(x[np.ix_(p,p)]) for x in (m,m.T,mi,mi.T) for p in Perm)
state2={key(m):i for i,m in enumerate(M)};T=np.empty((len(M),12),np.int32)
for j,(u,v) in enumerate(A):
 xx=M.copy();xx[:,v]^=xx[:,u];T[:,j]=[state2[key(m)] for m in xx]
assert np.all(T[T,np.arange(12)]==np.arange(len(M))[:,None])
gold=[state2[key(np.load(f,allow_pickle=False).astype(np.uint8))] for f in sorted((a.R/'Gold Matrices/Card_4').glob('*.npy'))];assert len(gold)==100
g=collections.defaultdict(list)
for i in np.flatnonzero((q<1e-4)&((dist==5)|(dist==6))):
 if int(i) not in gold:g[orb(M[i])].append(int(i))
rng=np.random.default_rng(603423)
train=[];test=[];groups={}
for d in (5,6):
 keys=sorted(k for k,z in g.items() if dist[z[0]]==d);rng.shuffle(keys);n=max(1,len(keys)//3)
 test+=list(itertools.chain.from_iterable(g[k] for k in keys[:n]));train+=list(itertools.chain.from_iterable(g[k] for k in keys[n:]));groups[str(d)]=dict(train_orbits=keys[n:],test_orbits=keys[:n])
assert not set(train)&set(test) and not set(train)&set(gold)
np.savez_compressed(P/'train.npz',states=M.reshape(len(M),16).astype('f'),packed=np.array([key(m) for m in M],np.uint16),T=T,train=np.array(train,np.int32),budget=dist[train].astype(np.int8),forbid=np.array(sorted(set(test)|set(gold)),np.int32),goal=np.array(state2[key(np.eye(4,dtype=np.uint8))],np.int32))
np.savez_compressed(P/'eval.npz',test=np.array(test,np.int32),testbudget=dist[test].astype(np.int8),distance=dist,base_q=q)
w,m=a.read_checkpoint(a.R/'trained_models/Card_4/identity-mix/alphacnot_4ALL_id.pkl',4)
np.savez_compressed('/tmp/consequence-reset-weights4.npz',**{f'{k}/{z}':v for k,aa in w['pi'].items() for z,v in aa.items()})
(P/'inputs.json').write_text(json.dumps(dict(model=m,archive_sha256=hashlib.sha256((BASE/'alpha_mix_all.npz').read_bytes()).hexdigest(),train_counts=collections.Counter(map(int,dist[train])),test_counts=collections.Counter(map(int,dist[test])),orbits=groups,train=train,test=test,gold=gold,seed=603423),indent=2))
print('train',len(train),collections.Counter(dist[train]),'test',len(test),collections.Counter(dist[test]),'orbits',[(d,len(z['train_orbits']),len(z['test_orbits'])) for d,z in groups.items()])
# independent uniform terminal probability diagnostic after fixed split
v=np.zeros(len(M));v[0]=1
for d in range(1,10):
 ids=np.flatnonzero(dist==d);z=T[ids];v[ids]=np.sum(v[z]*(dist[z]==d-1),1)/12
print('uniform train q mean/min/max',v[train].mean(),v[train].min(),v[train].max(),'base train max',q[train].max())
