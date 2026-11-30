import argparse,hashlib,json,time
from pathlib import Path
import numpy as np,torch
from torch import nn
from torch.nn import functional as F
import run
def main(a):
 old=json.loads(Path(a.source).read_text());seed=old['seed'];torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(seed);m=run.Model(old['arch']=='local');m.load_state_dict({k:torch.tensor(v,dtype=torch.float32) for k,v in old['weights'].items()});opt=torch.optim.Adam(m.parameters(),lr=.003);tr=np.random.default_rng(seed+410000);ar=np.random.default_rng(seed+420000);pr=torch.Generator().manual_seed(seed+430000);cnt=dict(attempts=0,wins=0,mixed=0,node_ticks=0,attention_pair_ticks=0);start=time.time()
 for i in range(1,1201):
  w=int(tr.integers(2,6));x,y=run.tasks(tr,24,w);x=np.repeat(x,8,0);y=np.repeat(y,8,0);eps=.3*torch.randn(6,len(x),w+1,32,generator=pr);logits=m(torch.from_numpy(x),6,eps if a.mode=='noise' else None);p=torch.sigmoid(logits.detach()).numpy();act=(ar.random(p.shape)<p).astype('f');r=(act==y).all(1).astype('f').reshape(-1,8);adv=(r-r.mean(1,keepdims=True)).reshape(-1)
  loss=(F.binary_cross_entropy_with_logits(logits,torch.from_numpy(act),reduction='none').sum(1)*torch.from_numpy(adv)).mean()
  opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step();cnt['attempts']+=len(x);cnt['wins']+=int(r.sum());cnt['mixed']+=int(((r.sum(1)>0)&(r.sum(1)<8)).sum());cnt['node_ticks']+=len(x)*(w+1)*6;cnt['attention_pair_ticks']+=len(x)*(w+1)**2*6
 E={}
 for w in (5,8,16,32,64,128):
  for kind in ('random','propagate','generate'):
   N=64 if w<=32 else 16 if w==64 else 8
   for T in ([6] if w==5 else [2*(w+1)]):E[f'{w}-{kind}-{T}']=run.ev(m,w,kind,T,90905+w+100*('random','propagate','generate').index(kind),N)
 R=dict(arch=old['arch'],seed=seed,mode=a.mode,fork_sha256=hashlib.sha256(Path(a.source).read_bytes()).hexdigest(),counts=cnt,eval=E,seconds=time.time()-start,weights={k:v.detach().numpy().tolist() for k,v in m.state_dict().items()})
 Path(a.out).write_text(json.dumps(R,separators=(',',':'))+'\n');print(old['arch'],seed,a.mode,E['32-random-66'],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--mode',choices=['ordinary','noise'],required=True);p.add_argument('--out',required=True);main(p.parse_args())
