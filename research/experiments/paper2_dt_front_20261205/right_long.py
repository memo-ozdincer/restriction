from pathlib import Path
import numpy as np,torch,sys,json
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
torch.set_num_threads(2);m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(P.parent/'paper2_progressive_native_invariants_20261203/progressive.pth',map_location='cpu',weights_only=True))
W=512;x=torch.ones(1,1,W,dtype=torch.float64)*-.5
# Native homogeneous trajectory equal all sites on infinite line; use 13-site model and override every site by center after each tick
u=torch.ones(1,1,13,dtype=torch.float64)*-.5
rows=[];states=[]
with torch.inference_mode():
 h=m.projection(x);b=m.projection(u);b=b[:,:,6:7].expand_as(b).clone();h[:,:,:16]=b[:,:,6:7]
 for t in range(4097):
  if t%64==0:
   z=m.head(h);marg=(z[0,0]-z[0,1]).numpy();hn=m.recur_block(torch.cat([h,x],1))
   row=dict(t=t,margin=marg[-4:].tolist(),residual=float((hn[:,:,-129:]-h[:,:,-129:]).abs().max()),nonhomogeneous=int(((h-b[:,:,6:7]).abs().max(1).values[0]>.01).sum()))
   rows.append(row);print(row,flush=True)
   states.append(h[0,:,-129:].numpy().copy())
  h=m.recur_block(torch.cat([h,x],1));b=m.recur_block(torch.cat([b,u],1));b=b[:,:,6:7].expand_as(b).clone();h[:,:,:16]=b[:,:,6:7]
(P/'right_long.json').write_text(json.dumps(rows,indent=2)+'\n')
np.savez_compressed(P/'right_long_states.npz',states=np.stack(states))
