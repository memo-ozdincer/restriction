import json,sys,time,hashlib
from pathlib import Path
import numpy as np,torch
from torch import nn
from torch.nn.functional import log_softmax
torch.set_num_threads(2)
ROOT=Path(__file__).parent; bank=np.load(ROOT.parent/'artifacts/ck1600_audit.npz')
states=bank['states'];T=bank['T'];z=bank['logits'];hold=bank['holdout'];look=np.full(65536,-1,dtype=np.int64);look[states]=np.arange(len(states));hi=look[hold];H=12;BUD=24;G=32;R=8;B=G*R;L=np.array([1,2,4,8,16]);lt=torch.tensor(L);tt=torch.tensor(T);zz=torch.tensor(z[L-1]);bits=torch.tensor(((states[:,None]>>np.arange(16))&1).astype('float32'));rng=np.random.default_rng(518741);tg=torch.Generator().manual_seed(518742);torch.manual_seed(518743)
class Sel(nn.Module):
 def __init__(self):super().__init__();self.net=nn.Sequential(nn.Linear(18,64),nn.Tanh(),nn.Linear(64,5))
 def forward(self,s,b,t):
  f=torch.cat([bits[s],b[:,None]/BUD,torch.full((len(s),1),t/H)],1)
  return self.net(f).masked_fill(lt[None,:]>b[:,None],-1e9)
m=Sel();opt=torch.optim.Adam(m.parameters(),lr=.001)
initial={k:v.detach().clone() for k,v in m.state_dict().items()}
def reset_roots(n):
 r=[]
 while len(r)<n:
  s=0
  for _ in range(int(rng.integers(1,9))):s=T[s,rng.integers(12)]
  if s and not np.isin(states[s],hold):r.append(s)
 return torch.tensor(r)
def rollout(roots,mode='learned',temperature=1.,fixed=4):
 s=roots.clone();b=torch.full_like(s,BUD);done=s==0;length=torch.zeros_like(s);ss=[];bs=[];ls=[];ac=[];vv=[]
 for t in range(H):
  live=(~done)&(b>0);s0=s.clone();b0=b.clone()
  if mode=='fixed':l=torch.full_like(s,int(np.where(L==fixed)[0][0]));live=live&(b>=fixed)
  else:
   can=lt[None,:]<=b[:,None].clamp_min(1)
   q=m(s,b.clamp_min(1),t) if mode=='learned' else torch.zeros((len(s),5)).masked_fill(~can,-1e9)
   l=torch.multinomial(q.softmax(-1),1,generator=tg).squeeze(1)
  p=(zz[l,s]/temperature).softmax(-1);a=torch.multinomial(p,1,generator=tg).squeeze(1)
  s=torch.where(live,tt[s,a],s);b-=lt[l]*live;length+=live;done=done|(s==0)
  ss.append(s0);bs.append(b0);ls.append(l);ac.append(a);vv.append(live)
 reward=torch.where(done,(13-length).float()/12,0.);return reward,torch.stack(ss),torch.stack(bs),torch.stack(ls),torch.stack(ac),torch.stack(vv),length,BUD-b,done
# only T and frozen logits in training; distance not loaded before evaluation.
hist=[];raw=[];start=time.monotonic()
for u in range(600):
 roots=reset_roots(G).repeat_interleave(R)
 with torch.no_grad():r,s,b,l,a,v,n,c,done=rollout(roots)
 rg=r.reshape(G,R);adv=torch.where(rg.max(1,keepdim=True).values==rg.min(1,keepdim=True).values,0.,(rg-rg.mean(1,keepdim=True))/(rg.std(1,unbiased=False,keepdim=True)+1e-6)).flatten()
 opt.zero_grad(set_to_none=True);loss=0
 for t in range(H):
  ids=v[t]
  if ids.any():loss=loss-(log_softmax(m(s[t,ids],b[t,ids],t),-1).gather(1,l[t,ids,None]).squeeze(1)*adv[ids]).sum()/B
 if isinstance(loss,torch.Tensor):loss.backward();opt.step()
 hist.append([u,int(done.sum()),float(r.mean()),int(c.sum()),int(n.sum()),int((rg.std(1,unbiased=False)>0).sum()),float(loss)])
 raw.append((s.numpy().astype('uint16'),b.numpy().astype('uint8'),l.numpy().astype('uint8'),a.numpy().astype('uint8'),v.numpy(),r.numpy(),adv.numpy(),roots.numpy().astype('uint16')))
 if (u+1)%100==0:
  print(u+1,hist[-1],time.monotonic()-start,flush=True)
  np.savez_compressed(ROOT/f'raw_{u+1}.npz',**{k:np.stack([x[i] for x in raw]) for i,k in enumerate(('s','b','l','a','valid','reward','adv','roots'))});raw=[]
torch.save(m.state_dict(),ROOT/'selector.pt')
final={k:v.detach().clone() for k,v in m.state_dict().items()}
# exact optimal path prob for fixed global budget, time determined by distance decrease only in audit
d=bank['d']; N=len(d); p=(zz.softmax(-1)).numpy();good=d[T]==d[:,None]-1
def exact(mode,temp=1,fixed=4):
 pv=(zz/temp).softmax(-1).numpy();V=np.zeros((N,BUD+1,H+1));V[d==0]=1
 # t backwards, b limited; only descending edges count at evaluation
 for t in range(H-1,-1,-1):
  for b in range(1,BUD+1):
   ix=np.arange(N)
   allowed=L<=b
   if mode=='fixed':
    q=np.tile((L==fixed)[None,:],(N,1)).astype(float);q[:,~allowed]=0
   elif mode=='uniform':q=np.tile(allowed[None,:],(N,1))/allowed.sum()
   else:
    with torch.no_grad():q=m(torch.arange(N),torch.full((N,),b),t).softmax(-1).numpy()
   val=np.zeros(N)
   for i,ll in enumerate(L):
    if ll<=b:val+=q[:,i]*(pv[i]*V[T,b-ll,t+1]*good).sum(1)
   V[:,b,t]=np.where(d==0,1,val)
 return V[hi,BUD,0]
def evalmode(name,mode,temp=1.,fixed=4):
 with torch.no_grad():r,s,b,l,a,v,n,c,done=rollout(torch.tensor(hi).repeat_interleave(32),mode,temp,fixed)
 n=n.numpy();done=done.numpy();c=c.numpy();opt=done&(n==np.repeat(d[hi],32))
 # independent scalar replay from packed matrix state; action row xor
 AA=[(i,j) for i in range(4) for j in range(4) if i!=j];I=sum(1<<(5*i) for i in range(4));root=np.repeat(hold,32)
 for k in range(len(root)):
  mat=int(root[k]);cc=0;nn=0
  for t in range(H):
   if v[t,k]:
    ia=int(a[t,k]);i,j=AA[ia];mat^=((mat>>(4*i))&15)<<(4*j);cc+=int(L[l[t,k]]);nn+=1
  assert (mat==I)==bool(done[k]) and cc==int(c[k]) and nn==int(n[k]) and cc<=BUD
 q=exact(mode,temp,fixed)
 np.savez_compressed(ROOT/f'{name}.npz',root=root,states=s.numpy(),actions=a.numpy(),depth=L[l.numpy()],valid=v.numpy(),length=n,cost=c,done=done,optimal=opt,q=q)
 return dict(exact_q=float(q.mean()),solved=int(done.sum()),optimal=int(opt.sum()),root_optimal=int(opt.reshape(512,32).any(1).sum()),root_solved=int(done.reshape(512,32).any(1).sum()),logical_calls=int(c.sum()),mean_length=float(n[done].mean()))
out={}
for name,sd in [('initial',initial),('trained',final)]:
 m.load_state_dict(sd);out[name]=evalmode(name,'learned')
out['uniform']=evalmode('uniform','uniform')
for ll in L:
 for temp in [1.,2.]:
  name=f'fixed{ll}_T{temp:g}';out[name]=evalmode(name,'fixed',temp,int(ll))
print(json.dumps(out,indent=2),flush=True)
(ROOT/'results.json').write_text(json.dumps(dict(results=out,history=hist,seconds=time.monotonic()-start),indent=2))
