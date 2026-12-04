from pathlib import Path
import sys,torch,numpy as np,json
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
torch.set_num_threads(2);m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(P/'progressive.pth',weights_only=True,map_location='cpu'))
b=np.array([[0]*8,[1]*8,[0,1]*4,[1,0,0,1,1,0,1,0]],float)
x=torch.tensor(b[:,None]-.5)
with torch.inference_mode():
 h=m.projection(x)
 for _ in range(128):h=m.recur_block(torch.cat([h,x],1))
 z=m.recur_block[0](torch.cat([h,x],1)); masks=[z]
 z=z.relu()
 for blk in m.recur_block[2]:
  a=blk.conv1(z);masks.append(a);q=blk.conv2(a.relu())+z;masks.append(q);z=q.relu()
 assert torch.equal(z,m.recur_block(torch.cat([h,x],1)))
 for i in range(4):
  print(i,[(float(a[i].abs().min()),int((a[i].abs()<1e-8).sum())) for a in masks],float((h[i]-z[i]).abs().max()))
 np.savez_compressed(P/'mask_witness.npz',inputs=b,state=h.numpy(),**{f'pre{i}':a.numpy() for i,a in enumerate(masks)})
