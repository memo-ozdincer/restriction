from pathlib import Path
import numpy as np,torch,sys,json
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(P.parent/'paper2_progressive_native_invariants_20261203/progressive.pth',map_location='cpu',weights_only=True))
def w(layer):return layer.weight.detach().numpy().sum(-1)
p=w(m.projection[0]);W=[w(m.recur_block[0])]+[w(z) for b in m.recur_block[2] for z in (b.conv1,b.conv2)]+[w(m.head[i]) for i in (0,2,4)]
x=-.5;h=np.maximum(p[:,0]*x,0);rows=[];masks=[];states=[]
for t in range(513):
 old=h.copy();z=W[0][:,:64]@h+W[0][:,64]*x;ss=[z>0];z=np.maximum(z,0)
 for i in (1,3):
  y=W[i]@z;ss.append(y>0);z=W[i+1]@np.maximum(y,0)+z;ss.append(z>0);z=np.maximum(z,0)
 h=z;masks.append(np.concatenate(ss));states.append(h.copy());v=W[7]@np.maximum(W[6]@np.maximum(W[5]@h,0),0)
 if t in (0,1,8,16,32,64,128,256,512):rows.append(dict(t=t+1,norm=float(np.max(h)),step=float(np.max(abs(h-old))),margin=float(v[0]-v[1])))
masks=np.array(masks);out=dict(rows=rows,last_changes=[int(np.count_nonzero(np.any(masks[-k:]!=masks[-1],axis=1))) for k in (16,32,64,128)],masks_periods=[(q,int(np.count_nonzero(np.any(masks[-128:-q]!=masks[-128+q:],axis=1)))) for q in range(1,17)])
(P/'bulk.json').write_text(json.dumps(out,indent=2)+'\n');np.savez_compressed(P/'bulk_states.npz',states=states,masks=masks)
print(out)
