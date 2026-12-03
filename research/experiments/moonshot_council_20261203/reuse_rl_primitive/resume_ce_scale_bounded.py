from pathlib import Path
import json,time,torch,numpy as np
import run_bounded as r
from fast_decoder import decode
HERE=Path(__file__).resolve().parent
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
rng=np.random.default_rng(914012);tests=0
for n in (2,3,4,8,16,64,128):
 for i in range(20):
  x=rng.standard_normal((n,n)).astype(np.float32)
  if i%2:x=np.round(x,1)
  a=r.collision_decode(x);b=decode(x);assert np.array_equal(a,b),(n,i,a,b);tests+=1
m=r.r.Model('static-key');m.load_state_dict(torch.load(HERE/'ce-43/stage3.pt',weights_only=True)['model']);m.eval()
with torch.no_grad():
 for n in (16,64,256):
  ids,f,y=r.r.bank(n,2,'cycle',8,710019+n);z=m(torch.from_numpy(r.r.xbits(ids,f)),1).numpy()
  for x in z:assert np.array_equal(r.collision_decode(x),decode(x));tests+=1
(HERE/'fast_decoder_audit.json').write_text(json.dumps(dict(all_equal=tests),indent=2)+'\n');print('equivalent',tests,flush=True)
r.collision_decode=decode
r.scale(m,HERE/'ce-43')
print('complete',flush=True)
