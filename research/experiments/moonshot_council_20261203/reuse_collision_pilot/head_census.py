import sys,json,time,hashlib
from pathlib import Path
import numpy as np,torch
P=Path(__file__).parent;L=P.parent/'latent_pilot';sys.path.insert(0,str(L));import run as r
torch.set_num_threads(4);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
N=1024;chunk=2048;HEADS=4;out={};raw={}
ids=np.arange(N);bits=torch.tensor((2*((ids[:,None]>>np.arange(10))&1)-1).astype('float32'))
for name in ('static-key-42','static-key-43'):
 m=r.Model('static-key');m.load_state_dict(torch.load(L/name/'final.pt',weights_only=True)['model']);m.eval();ranks=[];masses=[];margins=[];tt=time.perf_counter()
 with torch.no_grad():
  keys=m.block.k(m.block.nk(m.key(bits))).reshape(N,HEADS,-1).permute(1,0,2).contiguous();d=keys.shape[-1]
  for start in range(0,N*N,chunk):
   idx=np.arange(start,min(start+chunk,N*N));i=idx//N;j=idx%N
   h=m.e(torch.cat([bits[i],bits[j]],-1));q=m.block.q(m.block.n1(h)).reshape(len(i),HEADS,-1).permute(1,0,2)
   z=torch.bmm(q,keys.transpose(1,2))/(d**.5);target=z[:,:,j] if False else z.gather(-1,torch.tensor(j)[None,:,None].expand(HEADS,-1,1)).squeeze(-1)
   rank=(z>target[:,:,None]).sum(-1)+1;mass=(target-z.logsumexp(-1)).exp()
   # max competing score, mask target
   z.scatter_(-1,torch.tensor(j)[None,:,None].expand(HEADS,-1,1),float('-inf'));mar=target-z.max(-1).values
   ranks.append(rank.T.numpy().astype('uint16'));masses.append(mass.T.numpy());margins.append(mar.T.numpy())
   if (start//chunk)%128==0:print(name,start,time.perf_counter()-tt,flush=True)
 rank=np.concatenate(ranks);mass=np.concatenate(masses);margin=np.concatenate(margins);assert len(rank)==N*N
 raw[name+'-rank']=rank;raw[name+'-mass']=mass;raw[name+'-margin']=margin
 worst=np.argsort(margin.max(1))[:20]
 out[name]=dict(head_rank1=(rank==1).sum(0).tolist(),head_top2=(rank<=2).sum(0).tolist(),any_head_rank1=int((rank==1).any(1).sum()),any_head_top2=int((rank<=2).any(1).sum()),head_min_margin=margin.min(0).tolist(),head_mean_mass=mass.mean(0).tolist(),best_head_min_mass=float(mass.max(1).min()),worst=[dict(row=int(k//N),succ=int(k%N),ranks=rank[k].tolist(),margins=margin[k].tolist(),mass=mass[k].tolist()) for k in worst],seconds=time.perf_counter()-tt)
 print(name,out[name],flush=True)
(P/'head_census.json').write_text(json.dumps(out,indent=2));np.savez_compressed(P/'head_census_raw.npz',**raw)
