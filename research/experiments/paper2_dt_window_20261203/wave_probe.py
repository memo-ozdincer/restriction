from pathlib import Path
import numpy as np,torch,sys,json
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
torch.set_num_threads(2);m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(P.parent/'paper2_progressive_native_invariants_20261203/progressive.pth',map_location='cpu',weights_only=True))
W=512;x=torch.ones(1,1,W,dtype=torch.float64)*-.5
states=[];front=[]
with torch.inference_mode():
 h=m.projection(x)
 for t in range(145):
  if t>=80:
   z=m.head(h);good=(z[0,0]>z[0,1]).numpy();first=np.flatnonzero(~good);front.append(int(first[0]) if len(first) else W);states.append(h[0].numpy().copy())
  h=m.recur_block(torch.cat([h,x],1))
rows=[]
for q in range(1,17):
 for p in range(max(1,int(2.67*q)-2),int(2.67*q)+3):
  err=[]
  for a in range(24):
   pos=front[a];lo,hi=pos-20,pos+21
   assert lo>=0 and hi+p<W
   err.append(float(np.max(abs(states[a][:,lo:hi]-states[a+q][:,lo+p:hi+p]))))
  rows.append(dict(period=q,shift=p,max=max(err),median=float(np.median(err)),min=min(err)))
rows.sort(key=lambda x:x['max'])
out=dict(front=front,best=rows[:10],all=rows)
(P/'wave_probe.json').write_text(json.dumps(out,indent=2)+'\n')
print(out['best'],front)
