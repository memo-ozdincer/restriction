from pathlib import Path
import numpy as np,torch,sys,json
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
torch.set_num_threads(2);m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(P.parent/'paper2_progressive_native_invariants_20261203/progressive.pth',map_location='cpu',weights_only=True))
W=4096;x=torch.ones(1,1,W,dtype=torch.float64)*-.5
rows=[]
with torch.inference_mode():
 h=m.projection(x)
 for t in range(513):
  if t in (64,128,256,512):
   z=m.head(h);marg=(z[0,0]-z[0,1]).numpy();hnext=m.recur_block(torch.cat([h,x],1))
   row=dict(t=t,margin=marg[-64:].tolist(),residual=float((hnext[:,:,-129:]-h[:,:,-129:]).abs().max()))
   rows.append(row);print(t,row['residual'],row['margin'][-16:],flush=True)
  if t==512: np.save(P/'right_center.npy', h[0,:,-129:].numpy());break
  h=m.recur_block(torch.cat([h,x],1))
(P/'right_probe.json').write_text(json.dumps(rows,indent=2)+'\n')
