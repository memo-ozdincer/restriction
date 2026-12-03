from pathlib import Path
import sys,json,gzip,hashlib
import numpy as np
P=Path(__file__).resolve().parent;R=P.parents[3]
sys.path.insert(0,str(R/'research/experiments/standard_discovery_20261203/circuits'))
import alpha_access as a
S=R/'research/experiments';old=S/'alphacnot_deep_20261203/larger';C=S/'consequence_circuit'
weights,meta=a.read_checkpoint(a.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl',8)
assert meta['sha']=='0941c3a628670052c86153906c75f21bf1f8c65656c64a76a6d1029320d6a082'
w={k+'/'+v:q for k,z in weights['pi'].items() for v,q in z.items()};np.savez_compressed(P/'weights.npz',**w)
sets=[json.load(gzip.open(old/'8-raw.json.gz'))['gold'],json.load(gzip.open(C/'fresh.json.gz'))['gold'],json.loads((C/'confirm.json').read_text())['gold']]
used={np.asarray(x,np.uint8).tobytes() for d in sets for x in d}
def generate(seed,count):
 rng=np.random.default_rng(seed);out=[]
 while len(out)<count:
  x=rng.integers(2,size=(8,8),dtype=np.uint8);z=x.copy()
  for j in range(8):
   a=np.flatnonzero(z[j:,j])
   if not len(a):break
   k=j+a[0];z[[k,j]]=z[[j,k]]
   for i in range(j+1,8):
    if z[i,j]:z[i]^=z[j]
  else:
   if x.tobytes() not in used:out.append(x);used.add(x.tobytes())
 return np.stack(out)
test=generate(381993,100);train=generate(381994,64*16).reshape(64,16,8,8)
frames=json.loads((old/'8-summary.json').read_text())['coords'][1:];assert len(frames)==50
np.savez_compressed(P/'data.npz',train=train,test=test,frame_k=np.asarray([x[0] for x in frames]),frame_p=np.asarray([x[1] for x in frames]))
(P/'meta.json').write_text(json.dumps(dict(source=meta,train_seed=381994,test_seed=381993,excluded_old_roots=sum(map(len,sets)),source_head_sha=hashlib.sha256(b''.join(w[k].tobytes() for k in sorted(w))).hexdigest()),indent=2,default=str)+'\n')
print('prepared',sum(x.size for x in w.values()),len(used),len(train))
