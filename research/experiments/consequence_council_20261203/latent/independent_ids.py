import sys,argparse,torch
import numpy as np
from pathlib import Path
import run
from model_source import Model,sh,xbits
OUT=Path(__file__).parent
def gen(seed,b,n,L):
 r=np.random.default_rng(seed+991129);ids=np.stack([r.choice(1024,n,replace=False) for _ in range(b)]);f=np.argsort(r.random((b,L,n)),axis=-1);y=np.broadcast_to(np.arange(n),(b,n)).copy()
 for t in range(L):y=np.take_along_axis(f[:,t],y,1)
 return ids,f,y,np.stack([xbits(ids,f[:,t]) for t in range(L)],1)
run.gen=gen
# Reuse same verifier/decoder, panel scope limited to discriminating key-set dependence.
torch.set_num_threads(2)
p=argparse.ArgumentParser();p.add_argument('--checkpoint',required=True);p.add_argument('--name',required=True);q=p.parse_args()
m=Model('static-key');ck=torch.load(q.checkpoint,weights_only=True,map_location='cpu');m.load_state_dict(ck['model']);assert sh(m)==ck.get('model_hash',ck.get('hash'))
d=OUT/'independent_ids';d.mkdir(exist_ok=True)
run.evaluate(m,'cpu',d,q.name)
