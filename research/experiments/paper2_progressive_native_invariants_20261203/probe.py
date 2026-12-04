from pathlib import Path
import sys,hashlib,json,time
import numpy as np
import torch
P=Path(__file__).resolve().parent;S=P.parent/'paper2_deep_thinking_w2_20261203'
sys.path.insert(0,str(S))
from vendor.dt_net_1d import dt_net_recall_1d
f=P/'progressive.pth';assert hashlib.sha256(f.read_bytes()).hexdigest()=='53a5cfd5fa95c002e7d2b40b1354bcd42564beb4fb2166cbd3698ae5a1796aa5'
torch.set_num_threads(4);torch.manual_seed(0)
m=dt_net_recall_1d(64).eval();m.load_state_dict(torch.load(f,map_location='cpu',weights_only=True));rng=np.random.default_rng(19304)
out={};start=time.monotonic()
with torch.inference_mode():
 for W,N,ticks in [(8,256,[8,16,32,64,128]),(128,64,[64,128,256,512]),(512,16,[128,237,512,768])]:
  bits=((np.arange(N)[:,None]>>np.arange(W))&1).astype('f') if W==8 else rng.integers(2,size=(N,W)).astype('f')
  x=torch.tensor(bits[:,None]-.5);y=torch.tensor(np.bitwise_xor.accumulate(bits.astype('i'),axis=1)).long()
  h=m.projection(x);rows=[];snap={}
  for t in range(1,max(ticks)+1):
   old=h;h=m.recur_block(torch.cat([h,x],1))
   if t in ticks:
    z=m.head(h);diff=(z[:,1]-z[:,0])*(y*2-1)
    hh=h.numpy().transpose(0,2,1).copy();snap[str(t)]=hh
    rec=dict(t=t,exact=int((z.argmax(1)==y).all(1).sum()),min_margin=float(diff.min()),max_abs=float(h.abs().max()),rms=float(h.square().mean().sqrt()),delta_max=float((h-old).abs().max()),delta_rms=float((h-old).square().mean().sqrt()))
    rows.append(rec);print(W,rec,flush=True)
  np.savez_compressed(P/f'states{W}.npz',bits=bits,**snap);out[str(W)]=rows
(P/'probe.json').write_text(json.dumps(dict(rows=out,seconds=time.monotonic()-start,torch=torch.__version__,seed=19304),indent=2)+'\n')
