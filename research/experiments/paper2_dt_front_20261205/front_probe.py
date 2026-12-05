from pathlib import Path
import numpy as np,torch,sys,json,time
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
torch.set_num_threads(2);m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(P.parent/'paper2_progressive_native_invariants_20261203/progressive.pth',map_location='cpu',weights_only=True))
W=4096;x=torch.ones(1,1,W,dtype=torch.float64)*-.5
states=[];front=[];right=[];holes=[];margins=[];start=time.time()
with torch.inference_mode():
 h=m.projection(x)
 for t in range(1025):
  if t>=128:
   z=m.head(h);marg=(z[0,0]-z[0,1]).numpy();first=np.flatnonzero(marg<=0)
   f=int(first[0]) if len(first) else W
   front.append(f);right.append(int(first[-1]) if len(first) else W);holes.append(int(np.sum(marg>0))-f);margins.append(float(marg[:max(1,f-50)].min()) if f>50 else None)
   assert f>=50 and f+51<W
   states.append(h[0,:,f-50:f+51].numpy().copy())
  h=m.recur_block(torch.cat([h,x],1))
  if t%128==0:print(t,front[-1:] if front else [],time.time()-start,flush=True)
v=np.stack(states);f=np.array(front);rows=[]
for q in range(1,129):
 # match with shift equal to observed front displacement, not constant
 err=np.max(abs(v[q:]-v[:-q]),axis=(1,2));dx=f[q:]-f[:-q]
 rows.append(dict(q=q,all_max=float(err.max()),last_max=float(err[-256:].max()),last_median=float(np.median(err[-256:])),last_min=float(err[-256:].min()),dx=dict(zip(map(int,np.unique(dx)),map(int,np.unique(dx,return_counts=True)[1])))))
rows.sort(key=lambda x:x['last_max'])
np.savez_compressed(P/'windows.npz',states=v,front=f,right=np.array(right),holes=np.array(holes),margins=np.array(margins))
(P/'probe.json').write_text(json.dumps(dict(rows=rows,front=front,right=right,holes=holes,margins=margins,seconds=time.time()-start),indent=2)+'\n')
print(rows[:10],flush=True)
