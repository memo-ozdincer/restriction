from pathlib import Path
import numpy as np,torch,sys
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
torch.set_num_threads(2);m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(P.parent/'paper2_progressive_native_invariants_20261203/progressive.pth',map_location='cpu',weights_only=True))
w=[m.recur_block[0].weight]+[z.weight for b in m.recur_block[2] for z in (b.conv1,b.conv2)]+[m.head[i].weight for i in (0,2,4)]
np.savez(P/'weights.npz',**{f'W{i}':a.detach().numpy() for i,a in enumerate(w)})
