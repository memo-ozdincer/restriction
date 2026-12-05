from pathlib import Path
import numpy as np,torch,sys,json
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
torch.set_num_threads(2);m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(P.parent/'paper2_progressive_native_invariants_20261203/progressive.pth',map_location='cpu',weights_only=True))
W=161;c=np.load(P.parent/'paper2_dt_window_20261203/tiled_center.npy').reshape(W,64).T
x=torch.ones(1,1,W,dtype=torch.float64)*-.5
rows=[]
with torch.inference_mode():
 h=m.projection(x)
 for t in range(321):
  if t in (128,192,256,320):
   z=m.head(h);row=dict(t=t,distance=float(np.max(abs(h[0].numpy()-c))),margin=float((z[0,0]-z[0,1]).min()))
   rows.append(row);print(row,flush=True)
  h=m.recur_block(torch.cat([h,x],1))
(P/'collision_probe.json').write_text(json.dumps(rows,indent=2)+'\n')
