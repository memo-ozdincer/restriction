import numpy as np,torch,json
from pathlib import Path
import run
from model_source import Model,sh,xbits
OUT=Path(__file__).parent
torch.set_num_threads(2);m=Model('static-key');ck=torch.load(OUT/'gpu_1479388/direct.pt',weights_only=True,map_location='cpu');m.load_state_dict(ck['model']);m.eval();assert sh(m)==ck['hash']
rng=np.random.default_rng(1749261);B,N,L=64,16,64
ids=np.stack([rng.choice(1024,N,replace=False) for _ in range(B)]);f=np.argsort(rng.random((B,L,N)),axis=-1)
x=torch.from_numpy(np.stack([xbits(ids,f[:,t]) for t in range(L)],1));truth=f[:,0].copy()
with torch.no_grad():
 h=m.e(x[:,0])
 for t in range(1,L-1):
  h=run.compose(m,h,x[:,t]);truth=np.take_along_axis(f[:,t],truth,1)
 own=run.read(m,h,x[:,0]).argmax(-1).numpy();z=run.read(m,run.compose(m,h,x[:,-1]),x[:,0]);p=z.argmax(-1).numpy()
 y=np.take_along_axis(f[:,-1],truth,1);yy=np.take_along_axis(f[:,-1],own,1)
 acc=float((p==y).mean());rel=float((p==yy).mean());rank=float(np.median([len(np.unique(row)) for row in own]))
 r=dict(true_whole=int((p==y).all(1).sum()),relabel_whole=int((p==yy).all(1).sum()),true_row=acc,relabel_row=rel,own_rank_median=rank,own_prefix_accuracy=float((own==truth).mean()),n=B,gate=bool((p==y).all(1).mean()<.2 and rel-acc>=.2 and rel>=1.25*acc and rel>=.2 and rank>=8))
 print(r);(OUT/'relabel_gate.json').write_text(json.dumps(r,indent=2)+'\n');np.savez_compressed(OUT/'relabel_gate_raw.npz',ids=ids,f=f,own=own,truth=truth,final=y,relabel=yy,pred=p)
