from pathlib import Path
import numpy as np,sys,torch,json
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
torch.set_num_threads(2);m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(P/'progressive.pth',map_location='cpu',weights_only=True))
d=np.load(P/'mask_witness.npz');rows=[]
# Dense exact sign-map linearization using one batched basis per layer at 8 positions, float64 diagnostic.
def convmat(conv,n,channels):
 E=torch.eye(n*channels,dtype=torch.float64).reshape(n*channels,channels,n)
 with torch.no_grad():return conv(E).reshape(n*channels,-1).numpy().T
n=8;D=64*n;cs=[convmat(m.recur_block[0],n,65)[:,:D]]
for b in m.recur_block[2]:cs.extend([convmat(b.conv1,n,64),convmat(b.conv2,n,64)])
for i in range(4):
 masks=[(d[f'pre{k}'][i].reshape(-1)>0).astype(float) for k in range(5)]
 A=cs[0]*masks[0][:,None];B=A.copy()
 for k in [1,3]:
  A=(cs[k+1]@((cs[k]@A)*masks[k][:,None])+A)*masks[k+1][:,None]
 eig=float(np.max(np.abs(np.linalg.eigvals(A))));power=A.copy();norms=[]
 for j in range(1,65):
  if j in (1,2,4,8,16,32,64):norms.append([j,float(np.abs(power).sum(1).max())])
  power=power@A
 row=dict(input=i,local_spectral_radius=eig,power_inf=norms,ambiguous=int(sum((np.abs(d[f'pre{k}'][i])<1e-8).sum() for k in range(5))))
 print(row,flush=True);rows.append(row)
(P/'mask_geometry.json').write_text(json.dumps(rows,indent=2)+'\n')
