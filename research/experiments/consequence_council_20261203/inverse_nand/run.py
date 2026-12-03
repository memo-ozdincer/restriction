import argparse,hashlib,json,time
from pathlib import Path
import numpy as np, torch
from torch.nn import functional as F
G=16; N=6; R=8; X=16; STEPS=600
def targets(path):
 d=json.load(open(path));p=[];seen=set()
 for t in d:
  out=t['target'][0]
  # Construct only to decide eligibility, not used in actual search.
  tabs=[0,2]+[2*(i+2) for i in range(4)]
  gate=[]
  def neg(i):gate.append((i,i));return N+len(gate)-1
  vals={0:0,1:1}
  for i in range(4):vals[2*(i+1)]=i+2
  def get(v):
   if v not in vals:vals[v]=neg(vals[v^1])
   return vals[v]
  for i,(a,b) in enumerate(t['witness']['gates']):
   aa=get(a);bb=get(b);gate.append((aa,bb));v=2*(5+i);vals[v^1]=N+len(gate)-1
  q=get(t['witness']['outputs'][0])
  if len(gate)>G or out in seen:continue
  # Verify translation using scalar integer bit tables.
  vals2=[0,65535]+[sum(((r>>i)&1)<<r for r in range(X)) for i in range(4)]
  for a,b in gate:vals2.append(65535^(vals2[a]&vals2[b]))
  assert vals2[q]==out,(t['name'],vals2[q],out)
  seen.add(out);p.append(dict(name=t['name'],target=out,known_nand_upper=len(gate)))
 return p
def setup(p,dev):
 tt=torch.tensor([[((x>>i)&1) for i in range(4)] for x in range(X)],dtype=torch.float32,device=dev)
 base=torch.cat((torch.zeros(X,1,device=dev),torch.ones(X,1,device=dev),tt),-1)
 y=torch.tensor([[(t['target']>>i)&1 for i in range(X)] for t in p],dtype=torch.float32,device=dev).repeat_interleave(R,0)
 return base,y
def exact_batch(base,edges,out):
 b=len(edges);v=[base[:,i].expand(b,X) for i in range(N)]
 for i in range(G):
  z=torch.stack(v,1);a=z.gather(1,edges[:,i,0,None,None].expand(-1,1,X)).squeeze(1)
  c=z.gather(1,edges[:,i,1,None,None].expand(-1,1,X)).squeeze(1);v.append(1-a*c)
 return torch.stack(v,1).gather(1,out[:,None,None].expand(-1,1,X)).squeeze(1)
def hardsoft(logits,u,mask):
 z=(logits-(-u.clamp(1e-6,1-1e-6).log()).log()).masked_fill(~mask,-1e9)
 soft=z.softmax(-1);idx=z.argmax(-1);hard=F.one_hot(idx,z.shape[-1]).float()
 return hard+(soft-soft.detach()),idx
def forward(mode,base,sel,outsel,w):
 b=sel.shape[0]
 if mode=='plain':
  v=[base[:,i].expand(b,X) for i in range(N)]
  for i in range(G):
   x=torch.stack(v,1);a,c=torch.bmm(sel[:,i,:,:N+i],x).unbind(1);v.append(1-a*c)
  return torch.bmm(outsel[:,None],torch.stack(v,1)).squeeze(1)
 else:
  # Each input hidden state is settled on its actual supplied bit.
  leaf=w['obs'][base.long()]+w['bias'];h=torch.zeros_like(leaf)
  for _ in range(15):h=torch.tanh(h@w['self']+leaf)
  v=[h[:,i].expand(b,X,2) for i in range(N)];obs=w['obs'][2]+w['bias']
  for i in range(G):
   x=torch.stack(v,1).flatten(2);p=torch.bmm(sel[:,i,:,:N+i],x).reshape(b,2,X,2).sum(1);z=torch.zeros_like(p)
   for _ in range(5):z=torch.tanh(z@w['self']+p@w['left']+obs)
   v.append(z)
  h=torch.bmm(outsel[:,None],torch.stack(v,1).flatten(2)).reshape(b,X,2);l=h@w['out']+w['ob'];p=l.softmax(-1)[...,1];hard=(l[...,1]>l[...,0]).float()
  return hard+(p-p.detach())
def optimize(p,mode,dev,w):
 torch.manual_seed(411);base,y=setup(p,dev);b=len(y);rng=torch.Generator(device=dev).manual_seed(992)
 a=torch.randn((b,G,2,N+G),generator=rng,device=dev)*.1;o=torch.randn((b,N+G),generator=rng,device=dev)*.1;a.requires_grad_();o.requires_grad_()
 opt=torch.optim.Adam([a,o],lr=.08);mask=torch.arange(N+G,device=dev)[None,None,None,:]<(N+torch.arange(G,device=dev)[None,:,None,None])
 first=np.full(b,-1);best=np.full(b,X+1);wins={};history=[];start=time.time()
 for step in range(STEPS):
  sel,edges=hardsoft(a,torch.rand(a.shape,generator=rng,device=dev),mask);outsel,oi=hardsoft(o,torch.rand(o.shape,generator=rng,device=dev),torch.ones_like(o,dtype=torch.bool))
  z=forward(mode,base,sel,outsel,w)
  with torch.no_grad():
   exact=exact_batch(base,edges,oi);assert torch.equal(z.detach(),exact),(mode,step)
   err=(exact!=y).sum(1).cpu().numpy();improved=err<best;best=np.minimum(best,err);fresh=(err==0)&(first<0);first[fresh]=step
   if step==0: initial=(edges.cpu().numpy(),oi.cpu().numpy())
   if np.any(fresh):
    e=edges.cpu().numpy();q=oi.cpu().numpy()
    for k in np.flatnonzero(fresh):wins[str(k)]=dict(step=step,edges=e[k].tolist(),out=int(q[k]))
  loss=(z-y).square().mean();opt.zero_grad();loss.backward();opt.step()
  if step%50==0 or step==STEPS-1:
   history.append([step,int((first>=0).sum()),int((first.reshape(-1,R)>=0).any(1).sum()),float(err.mean())]);print(mode,history[-1],flush=True)
 return dict(mode=mode,first=first.tolist(),best=best.tolist(),wins=wins,history=history,seconds=time.time()-start,initial_edges=initial[0].tolist(),initial_out=initial[1].tolist())
def local(p,initial):
 rng=np.random.default_rng(123);e=np.asarray(initial['initial_edges']);o=np.asarray(initial['initial_out']);b=len(e);y=np.repeat([t['target'] for t in p],R).astype(np.uint64);base=np.array([0,65535]+[sum(((r>>i)&1)<<r for r in range(X)) for i in range(4)],np.uint64);mask=np.uint64(65535)
 def eval(e,o):
  v=np.empty((b,N+G),np.uint64);v[:,:N]=base;rows=np.arange(b)
  for i in range(G):v[:,N+i]=mask^(v[rows,e[:,i,0]]&v[rows,e[:,i,1]])
  a=v[rows,o]^y;return np.array([int(x).bit_count() for x in a])
 err=eval(e,o);first=np.full(b,-1);best=err.copy();stale=np.zeros(b,int);wins={};history=[];start=time.time()
 for step in range(STEPS):
  if step:
   ee=e.copy();oo=o.copy()
   for _ in range(2):
    k=rng.integers(2*G+1,size=b);mut=rng.random(b)<(.5 if _ else 1)
    for j in np.flatnonzero(mut):
     if k[j]==2*G:oo[j]=rng.integers(N+G)
     else:ee[j,k[j]//2,k[j]%2]=rng.integers(N+k[j]//2)
   restart=stale>=50
   for j in np.flatnonzero(restart):
    for i in range(G):ee[j,i]=rng.integers(N+i,size=2)
    oo[j]=rng.integers(N+G)
   er=eval(ee,oo);better=er<err;accept=(er<=err)|restart;e[accept]=ee[accept];o[accept]=oo[accept];err[accept]=er[accept];stale+=1;stale[better|restart]=0
  best=np.minimum(best,err);fresh=(err==0)&(first<0);first[fresh]=step
  for k in np.flatnonzero(fresh):wins[str(k)]=dict(step=step,edges=e[k].tolist(),out=int(o[k]))
  if step%50==0 or step==STEPS-1:history.append([step,int((first>=0).sum()),int((first.reshape(-1,R)>=0).any(1).sum()),float(err.mean())])
 return dict(mode='local',first=first.tolist(),best=best.tolist(),wins=wins,history=history,seconds=time.time()-start)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=Path('results.json'));ap.add_argument('--device',default='cuda');ap.add_argument('--smoke',action='store_true');a=ap.parse_args();global STEPS
 if a.smoke:STEPS=2
 torch.set_num_threads(1);dev=torch.device(a.device);p=targets(Path('epfl4.json'))
 if a.smoke:p=p[:2]
 print('targets',len(p),flush=True);w={k:torch.tensor(v,device=dev) for k,v in json.load(open('certified_weights.json'))['weights'].items()}
 q=[]
 for mode in ['plain','learned']:
  q.append(optimize(p,mode,dev,w));a.out.write_text(json.dumps(dict(tasks=p,results=q,steps=STEPS,restarts=R),indent=2))
 q.append(local(p,q[0]));a.out.write_text(json.dumps(dict(tasks=p,results=q,steps=STEPS,restarts=R),indent=2))
if __name__=='__main__':main()
