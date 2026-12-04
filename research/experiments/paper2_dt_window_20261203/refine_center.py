from pathlib import Path
import numpy as np,torch,sys
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
torch.set_num_threads(2);m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(P.parent/'paper2_progressive_native_invariants_20261203/progressive.pth',map_location='cpu',weights_only=True))
d=np.load(P/'probe_states.npz');h=torch.tensor(d['w512t256'][0:1]);x=torch.ones(1,1,512,dtype=torch.float64)*-.5
with torch.inference_mode():
 for t in range(256):h=m.recur_block(torch.cat([h,x],1))
np.save(P/'refined_center.npy',h.numpy()[0])
