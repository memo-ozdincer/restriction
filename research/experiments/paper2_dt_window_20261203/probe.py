from pathlib import Path
import numpy as np,sys,hashlib,json,torch,time
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
f=P.parent/'paper2_progressive_native_invariants_20261203/progressive.pth';assert hashlib.sha256(f.read_bytes()).hexdigest()=='53a5cfd5fa95c002e7d2b40b1354bcd42564beb4fb2166cbd3698ae5a1796aa5'
torch.set_num_threads(2)
m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(f,map_location='cpu',weights_only=True))
rows=[];data={}
with torch.inference_mode():
 for W in (128,512):
  bits=np.stack([np.zeros(W),np.ones(W),np.arange(W)%2,1-np.arange(W)%2]);x=torch.tensor(bits[:,None]-.5)
  y=np.bitwise_xor.accumulate(bits.astype(int),axis=1);h=m.projection(x)
  for t in range(257):
   if t in (0,1,8,16,32,64,128,256):
    z=m.head(h).numpy();hh=h.numpy().copy()
    margin=(z[:,1]-z[:,0])*(2*y-1)
    q=m.recur_block(torch.cat([h,x],1));res=(q-h).abs().amax((1,2)).numpy()
    r=dict(width=W,t=t,correct=(margin>0).sum(1).tolist(),min_margin=margin.min(1).tolist(),residual=res.tolist())
    rows.append(r);print(r,flush=True);data[f'w{W}t{t}']=hh
   h=m.recur_block(torch.cat([h,x],1))
  data[f'w{W}bits']=bits
np.savez_compressed(P/'probe_states.npz',**data)
(P/'probe.json').write_text(json.dumps(rows,indent=2)+'\n')
