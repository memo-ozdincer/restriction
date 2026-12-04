from pathlib import Path
import numpy as np,torch,sys,json
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
torch.set_num_threads(2);m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(P.parent/'paper2_progressive_native_invariants_20261203/progressive.pth',map_location='cpu',weights_only=True))
d=np.load(P/'probe_states.npz');h=d['w512t256'];bits=d['w512bits']
rows=[]
with torch.inference_mode():
 for i in range(4):
  z=torch.tensor(h[i:i+1]);x=torch.tensor(bits[i:i+1,None]-.5);a=m.recur_block[0](torch.cat([z,x],1));pre=[a];z=a.relu()
  for b in m.recur_block[2]:
   a=b.conv1(z);pre.append(a);a=b.conv2(a.relu())+z;pre.append(a);z=a.relu()
  period=1 if i==0 else 2 if i==1 else 4
  center=h[i,:,256:256+period];v=center[:,(np.arange(512)-256)%period]
  er=np.abs(h[i]-v).max(0);masks=np.stack([(a[0].numpy()>0).astype(int) for a in pre]);amb=np.stack([(np.abs(a[0].numpy())<1e-8).astype(int) for a in pre]);masks[amb==1]=0
  print(i,'center diff',[(B,float(er[B:-B].max())) for B in (8,16,24,32,48,64,96,128)],'active per layer',masks[:,:,256].sum(1),'amb per layer',amb[:,:,256].sum(1),'amb count',amb.sum((1,2)),flush=True)
  repeat=masks[:,:,256:256+period][:,:,(np.arange(512)-256)%period]
  mchange=np.any(masks!=repeat,axis=(0,1));br=np.where(mchange)[0];print('mask border max depth',max(min(x,511-x) for x in br) if len(br) else -1,flush=True)
