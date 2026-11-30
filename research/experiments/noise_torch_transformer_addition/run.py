import argparse,hashlib,json,math,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
class Block(nn.Module):
 def __init__(self,local,H=32,heads=4):
  super().__init__();self.H=H;self.heads=heads;self.local=local;self.norm1=nn.LayerNorm(H);self.norm2=nn.LayerNorm(H);self.qkv=nn.Linear(H,3*H);self.proj=nn.Linear(H,H);self.ff=nn.Sequential(nn.Linear(H,64),nn.GELU(),nn.Linear(64,H));self.bias=nn.Parameter(torch.zeros(heads,17))
 def forward(self,h):
  B,N,H=h.shape;q,k,v=self.qkv(self.norm1(h)).reshape(B,N,3,self.heads,H//self.heads).permute(2,0,3,1,4)
  i=torch.arange(N,device=h.device);dist=i[None,:]-i[:,None];mask=self.bias[:,dist.clamp(-8,8)+8]
  if self.local:mask=mask.masked_fill((dist.abs()>1)[None],float('-inf'))
  att=F.scaled_dot_product_attention(q,k,v,attn_mask=mask[None],dropout_p=0.)
  h=h+self.proj(att.transpose(1,2).reshape(B,N,H));return h+self.ff(self.norm2(h))
class Model(nn.Module):
 def __init__(self,local):
  super().__init__();self.enc=nn.Linear(5,32);self.processor=Block(local);self.out=nn.Linear(32,1);self.norm=nn.LayerNorm(32)
 def forward(self,x,T,noise=None):
  h=self.enc(x)
  for t in range(T):
   h=self.processor(h)
   if noise is not None:h=h+noise[t]
  return self.out(self.norm(h)).squeeze(-1)
def tasks(rng,B,w,kind='random'):
 a=rng.integers(2,size=(B,w));b=rng.integers(2,size=(B,w));c=rng.integers(2,size=B)
 if kind=='propagate':b=1-a
 elif kind=='generate':
  b=1-a;c[:]=0;j=rng.integers(max(1,w//4),size=B)
  for i,t in enumerate(j):a[i,t]=b[i,t]=1
 N=w+1;x=np.zeros((B,N,5),'f');x[:,:w,0]=a;x[:,:w,1]=b;x[:,0,2]=c;x[:,0,3]=1;x[:,-1,4]=1
 values=[sum(int(v)<<j for j,v in enumerate(A))+sum(int(v)<<j for j,v in enumerate(BB))+int(C) for A,BB,C in zip(a,b,c)];y=np.array([[(v>>j)&1 for j in range(N)] for v in values],'f')
 # independently verify bit recurrence (not passed to model)
 cy=c.copy();yy=[]
 for j in range(w):v=a[:,j]+b[:,j]+cy;yy.append(v%2);cy=v//2
 yy.append(cy);assert np.array_equal(y,np.stack(yy,1))
 return x,y
def ev(m,w,kind,T,seed,N):
 x,y=tasks(np.random.default_rng(seed),N,w,kind);z=[]
 with torch.no_grad():
  for i in range(0,N,8):z.append(m(torch.from_numpy(x[i:i+8]),T).numpy())
 z=np.concatenate(z);p=np.exp(-np.logaddexp(0.,-z));g=(z>0)==y;q=np.where(y,p,1-p);return dict(n=N,greedy=int(g.all(1).sum()),bit_greedy=float(g.mean()),expected=float(q.astype('d').prod(1).mean()),ticks=T,bank_sha256=hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest())
def main(a):
 start=time.time();torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(a.seed);m=Model(a.arch=='local');opt=torch.optim.Adam(m.parameters(),lr=.003);tr=np.random.default_rng(a.seed+10000);ar=np.random.default_rng(a.seed+20000);pr=torch.Generator().manual_seed(a.seed+30000);cnt=dict(attempts=0,wins=0,mixed=0,node_ticks=0,attention_pair_ticks=0);fork=None
 def digest():
  h=hashlib.sha256()
  for p in m.parameters():h.update(p.detach().numpy().tobytes())
  for v in opt.state.values():
   for k in sorted(v):h.update(v[k].detach().numpy().tobytes())
  return h.hexdigest()
 for i in range(1,3001):
  w=int(tr.integers(2,6));x,y=tasks(tr,24,w);x=np.repeat(x,8,0);y=np.repeat(y,8,0);eps=.3*torch.randn(6,len(x),w+1,32,generator=pr);logits=m(torch.from_numpy(x),6,eps if a.mode.endswith('noise') and i>1800 else None);p=torch.sigmoid(logits.detach()).numpy();act=(ar.random(p.shape)<p).astype('f');r=(act==y).all(1).astype('f').reshape(-1,8);adv=(r-r.mean(1,keepdims=True)).reshape(-1)
  if a.mode.startswith('ce'):loss=F.binary_cross_entropy_with_logits(logits,torch.from_numpy(y),reduction='none').sum(1).mean()
  else:loss=(F.binary_cross_entropy_with_logits(logits,torch.from_numpy(act),reduction='none').sum(1)*torch.from_numpy(adv)).mean()
  opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step();cnt['attempts']+=len(x);cnt['wins']+=int(r.sum());cnt['mixed']+=int(((r.sum(1)>0)&(r.sum(1)<8)).sum());cnt['node_ticks']+=len(x)*(w+1)*6;cnt['attention_pair_ticks']+=len(x)*(w+1)**2*6
  if i==1800:fork=digest()
  if i in (1000,1800,3000):print(a.arch,a.mode,a.seed,i,ev(m,5,'random',6,90905,64)['expected'],flush=True)
 E={}
 for w in (5,8,16,32,64,128):
  for kind in ('random','propagate','generate'):
   N=64 if w<=32 else 16 if w==64 else 8
   for T in ([6] if w==5 else [2*(w+1)]):E[f'{w}-{kind}-{T}']=ev(m,w,kind,T,90905+w+100*('random','propagate','generate').index(kind),N)
 R=dict(arch=a.arch,mode=a.mode,seed=a.seed,params=sum(v.numel() for v in m.parameters()),fork=fork,counts=cnt,eval=E,seconds=time.time()-start,weights={k:v.detach().numpy().tolist() for k,v in m.state_dict().items()},torch=torch.__version__)
 Path(a.out).write_text(json.dumps(R,separators=(',',':'))+'\n');print(a.arch,a.mode,a.seed,E['32-random-66'],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--arch',choices=['global','local'],required=True);p.add_argument('--mode',choices=['rl','rl_noise','ce','ce_noise'],required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--out',required=True);main(p.parse_args())
