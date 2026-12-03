"""Weights-only extraction and complete embedded GL3 root preparation.
Run with Python that has torch and NumPy; never load archive data or repo Python.
"""
import io,zipfile,hashlib,json
from pathlib import Path
import numpy as np,torch
P=Path('/tmp/deep-alpha-transfer');P.mkdir(exist_ok=True);model=Path('/tmp/cnotrl-research/model/best_model_8.zip')
with zipfile.ZipFile(model) as z:
 raw=z.read('policy.pth')
 sd=torch.load(io.BytesIO(raw),weights_only=True,map_location='cpu')
assert all(isinstance(v,torch.Tensor) and v.dtype==torch.float32 and torch.isfinite(v).all() for v in sd.values())
w={k:v.numpy() for k,v in sd.items()}
np.savez(P/'cnotrl-weights.npz',**w)
keys=['mlp_extractor.policy_net.0','mlp_extractor.policy_net.2','action_net']
for k,shape in zip(keys,[(64,64),(64,64),(56,64)]):assert w[k+'.weight'].shape==shape and w[k+'.bias'].shape==(shape[0],)
I=sum(1<<(9*i) for i in range(8));R={I};q=[I]
for x in q:
 for i in range(3):
  for j in range(3):
   if i==j:continue
   y=x^(((x>>(8*i))&255)<<(8*j))
   if y not in R:R.add(y);q.append(y)
assert len(R)==168
recorded=Path(__file__).with_name('cnotrl.json')
roots=[r['state'] for r in json.loads(recorded.read_text())['full8-exact-GL3']['rows']] if recorded.exists() else sorted(R)
assert set(roots)==R
(P/'cnotrl-roots.txt').write_text(''.join(str(x)+'\n' for x in roots))
x=((np.array(q,np.uint64)[:,None]>>np.arange(64,dtype=np.uint64))&1).astype('f')
a=x.copy();b=torch.from_numpy(x.copy())
for j,k in enumerate(keys):
 a=a@w[k+'.weight'].T+w[k+'.bias'];b=torch.nn.functional.linear(b,sd[k+'.weight'],sd[k+'.bias'])
 if j<2:a=np.tanh(a);b=torch.tanh(b)
assert np.max(np.abs(a-b.numpy()))<.001
print('archive',hashlib.sha256(model.read_bytes()).hexdigest(),'float32 logit difference',np.max(np.abs(a-b.numpy())))
