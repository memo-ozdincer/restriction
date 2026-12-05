import sys,os,json,time
from pathlib import Path
import numpy as np,torch
P=Path(__file__).resolve().parent
if (P/'vendor').exists():sys.path.insert(0,str(P))
else:sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
torch.set_num_threads(int(os.environ.get('THREADS','8')));torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.set_float32_matmul_precision('highest')
cp=P/'progressive.pth' if (P/'progressive.pth').exists() else P.parent/'paper2_progressive_native_invariants_20261203/progressive.pth'
net=dt_net_recall_1d(64).eval();net.load_state_dict(torch.load(cp,map_location='cpu',weights_only=True),strict=True)
def recur(x,h):return net.recur_block(torch.cat([h,x],1))
def targ(x):return torch.from_numpy(np.bitwise_xor.accumulate((x[:,0].numpy()>0).astype(np.int64),axis=1))
def traj(x,y,h,T,j,trigger=False):
 h=h.clone();proj=net.projection(x);changed=torch.zeros(len(x),dtype=torch.bool);tr=torch.zeros(len(x),dtype=torch.bool);rows=[]
 for t in range(T+1):
  e=net.head(h).argmax(1)!=y
  changed|=(~e[:,j:]).any(1)
  if trigger and t==16:
   tr=~changed;h[tr,:,j-3:j+4]=proj[tr,:,j-3:j+4];e=net.head(h).argmax(1)!=y
  rows.append(e.numpy().copy())
  if t<T:h=recur(x,h)
 return np.stack(rows,1),tr.numpy()
def persistent(e):return np.where(~e[:,-1].any(1),np.maximum(0,np.where(e.any(2),np.arange(e.shape[1])[None,:],-1).max(1)+1),e.shape[1])
raws={};out=[];t0=time.perf_counter()
with torch.inference_mode():
 for W,N in [(128,48),(512,24)]:
  rng=np.random.default_rng(991204000+W);b=rng.integers(0,2,(N,W),dtype=np.int64);x=torch.tensor(2*b-1,dtype=torch.float32)[:,None];y=targ(x);h=net.projection(x)
  for _ in range(W):h=recur(x,h)
  original=(net.head(h).argmax(1)==y).all(1).numpy();raws[f'b{W}']=b
  for j in (W//8,W//2,W*7//8):
   xp=x.clone();xp[:,:,j]*=-1;yp=targ(xp)
   raw,_=traj(xp,yp,h,W,j);new,tr=traj(xp,yp,h,W,j,True);cold,_=traj(xp,yp,net.projection(xp),W,j)
   noop,_=traj(x,y,h,W,j);qual=original&~cold[:,-1].any(1)&~noop.any((1,2))
   assert np.array_equal(raw[~tr],new[~tr])
   ret=dict(width=W,j=j,n=N,qual=int(qual.sum()),trigger=int((tr&qual).sum()),raw=int((~raw[qual,-1].any(1)).sum()),conditional=int((~new[qual,-1].any(1)).sum()),cold=int((~cold[qual,-1].any(1)).sum()),prefix_errors=int(new[qual,:,:j].sum()),raw_persistent=persistent(raw[qual]).tolist(),trigger_persistent=persistent(new[qual]).tolist(),cold_persistent=persistent(cold[qual]).tolist());print(ret,flush=True);out.append(ret)
   for k,v in [('raw',raw),('trigger',new),('cold',cold),('triggered',tr),('qualified',qual)]:raws[f'w{W}_j{j}_{k}']=v
np.savez_compressed(P/'fresh_raw.npz',**raws);(P/'fresh.json').write_text(json.dumps(dict(rows=out,wall=time.perf_counter()-t0),indent=2))
