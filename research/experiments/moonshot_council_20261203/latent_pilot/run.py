import argparse,copy,hashlib,json,math,os,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

K=10;W=64;HEADS=4;UPDATES=6000;B=48
def gen(rng,b,n,p,cycle=None):
 ids=np.asarray([rng.choice(2**K,n,replace=False) for _ in range(b)],dtype=np.int64)
 f=np.empty((b,n),dtype=np.int64)
 for j in range(b):
  single=(rng.random()<.5) if cycle is None else cycle
  if single:
   order=rng.permutation(n);f[j,order]=np.roll(order,-1)
  else:f[j]=rng.permutation(n)
 # Rows and labels random; f indices refer to physical rows.
 y=powseq(f,p);assert np.array_equal(y,powjump(f,p))
 return ids,f,y
def powseq(f,p):
 y=np.tile(np.arange(f.shape[1]),(len(f),1))
 for _ in range(p):y=np.take_along_axis(f,y,axis=1)
 return y
def powjump(f,p):
 y=np.tile(np.arange(f.shape[1]),(len(f),1));g=f.copy()
 while p:
  if p&1:y=np.take_along_axis(g,y,axis=1)
  p>>=1
  if p:g=np.take_along_axis(g,g,axis=1)
 return y
def xbits(ids,f):
 vals=np.take_along_axis(ids,f,axis=1);shift=np.arange(K)
 return np.concatenate((2*((ids[...,None]>>shift)&1)-1,2*((vals[...,None]>>shift)&1)-1),axis=-1).astype(np.float32)
def digest(ids,f,p):
 # Canonical identity includes actual labels, mapping and requested power, insensitive to row order.
 val=np.take_along_axis(ids,f,axis=1);o=ids.argsort(1);i=np.take_along_axis(ids,o,axis=1);v=np.take_along_axis(val,o,axis=1)
 return [hashlib.sha256(np.stack((a,b),1).astype('<u2').tobytes()+int(p).to_bytes(2,'little')).digest() for a,b in zip(i,v)]
class Block(nn.Module):
 def __init__(self,d):
  super().__init__();self.d=d
  self.n1=nn.LayerNorm(d);self.nk=nn.LayerNorm(d);self.q=nn.Linear(d,d);self.k=nn.Linear(d,d);self.v=nn.Linear(d,d);self.o=nn.Linear(d,d)
  self.n2=nn.LayerNorm(d);self.ff=nn.Sequential(nn.Linear(d,2*d),nn.GELU(),nn.Linear(2*d,d))
 def forward(self,h,k):
  a=self.n1(h);ks=self.nk(k);b,n,d=h.shape
  def s(x):return x.reshape(b,n,HEADS,d//HEADS).transpose(1,2)
  out=F.scaled_dot_product_attention(s(self.q(a)),s(self.k(ks)),s(self.v(a))).transpose(1,2).reshape(b,n,d)
  h=h+self.o(out);return h+self.ff(self.n2(h))
class Model(nn.Module):
 def __init__(self,arch,d=W):
  super().__init__();self.arch=arch;self.e=nn.Linear(2*K,d);self.key=nn.Linear(K,d);self.block=Block(d);self.outnorm=nn.LayerNorm(d);self.outq=nn.Linear(d,d);self.outk=nn.Linear(d,d)
 def logits(self,h,keys):
  q=self.outq(self.outnorm(h));k=self.outk(keys)
  return torch.matmul(q,k.transpose(1,2))/math.sqrt(h.shape[-1])
 def forward(self,x,T,trace=False):
  h=self.e(x);keys=self.key(x[...,:K]);outs=[]
  if trace:outs.append(self.logits(h,keys))
  for t in range(T):
   h=self.block(h,keys if self.arch=='static-key' else h+keys)
   if trace:outs.append(self.logits(h,keys))
  return torch.stack(outs,1) if trace else self.logits(h,keys)
def devto(a,dev):return torch.from_numpy(a).to(dev)
def sh(m):
 hh=hashlib.sha256()
 for k,v in sorted(m.state_dict().items()):hh.update(k.encode());hh.update(v.detach().cpu().contiguous().numpy().tobytes())
 return hh.hexdigest()
def bank(n,p,kind,N,seed):
 ids,f,y=gen(np.random.default_rng(seed),N,n,p,cycle=kind=='cycle');return ids,f,y
def cfb(n,p,N,seed):
 rng=np.random.default_rng(seed);ids,f,y=gen(rng,N,n,p,cycle=True);g=f.copy()
 for i in range(N):
  a,b=rng.choice(n,2,replace=False);g[i,[a,b]]=g[i,[b,a]]
 yy=powseq(g,p);assert np.array_equal(yy,powjump(g,p))
 mask=(y!=yy).any(1);return ids[mask],f[mask],g[mask],y[mask],yy[mask]
def sets():
 z={}
 for p in (1,2,4,8):
  for kind in ('cycle','random'):
   n=16;key=f'{n}-{p}-{kind}';z[key]=bank(n,p,kind,128,77100+100*n+p+1000*(kind=='cycle'))
 cf=cfb(16,8,128,85123)
 return z,cf
@torch.no_grad()
def pred(m,ids,f,p,dev,bs=32,trace=False):
 T=int(math.log2(p));out=[]
 for i in range(0,len(ids),bs):
  x=devto(xbits(ids[i:i+bs],f[i:i+bs]),dev);z=m(x,T,trace=trace);out.append(z.argmax(-1).cpu().numpy())
 return np.concatenate(out)
@torch.no_grad()
def evaluate(m,dev,z,cf=None,save=None):
 r={}
 for key,(ids,f,y) in z.items():
  n,p,kind=key.split('-');n,p=int(n),int(p);pa=pred(m,ids,f,p,dev,max(1,min(32,32768//n)),False);good=(pa==y)
  r[key]=dict(n=len(ids),whole=int(good.all(1).sum()),node=int(good.sum()),nodes=int(good.size),T=int(math.log2(p)),pair_ticks=int(len(ids)*n*n*int(math.log2(p))),decoder_pairs=int(len(ids)*n*n))
  if save is not None:save[key+'_ids']=ids;save[key+'_f']=f;save[key+'_y']=y;save[key+'_pred']=pa
 if cf is not None:
  ids,f,g,y,yy=cf;n=ids.shape[1];p=n//2
  a=pred(m,ids,f,p,dev);b=pred(m,ids,g,p,dev);aa=(a==y).all(1);bb=(b==yy).all(1)
  r['cf']=dict(n=len(ids),a=int(aa.sum()),b=int(bb.sum()),both=int((aa&bb).sum()),answer_changes=int((a!=b).any(1).sum()))
  if save is not None:
   for k,v in [('ids',ids),('f',f),('g',g),('y',y),('yy',yy),('a',a),('b',b)]:save['cf_'+k]=v
 return r
def qualify(r):
 return all(v['whole']/v['n']>=.90 for k,v in r.items() if k!='cf') and r['cf']['both']/r['cf']['n']>=.80

def train(m,dev,seed,arch,steps,out,smoke):
 m.train();opt=torch.optim.AdamW(m.parameters(),lr=.001)
 z,cf=sets();exclude=set()
 for key,(ids,f,y) in z.items():exclude.update(digest(ids,f,int(key.split('-')[1])))
 for f in [cf[1],cf[2]]:exclude.update(digest(cf[0],f,8))
 rng=np.random.default_rng(18000+seed);train_hash=hashlib.sha256();all_ids=[];losses=[];counts=[];start=time.time();work=0;calls=0
 for u in range(steps):
  n=int(rng.choice((8,16)));p=int(rng.choice((1,2,4,8)));ids,f,y=gen(rng,B,n,p)
  hs=digest(ids,f,p)
  while set(hs)&exclude:
   ids,f,y=gen(rng,B,n,p);hs=digest(ids,f,p)
  # Avoid heldout identities; duplicates within training not excluded.
  train_hash.update(b''.join(hs));all_ids.append(np.frombuffer(b''.join(hs),dtype='S32'))
  x=devto(xbits(ids,f),dev);yy=devto(y,dev);T=int(math.log2(p));logits=m(x,T)
  loss=F.cross_entropy(logits.reshape(-1,n),yy.flatten());opt.zero_grad(set_to_none=True);loss.backward();opt.step()
  losses.append(float(loss));counts.append(int((logits.detach().argmax(-1)==yy).all(1).sum()));work+=B*n*n*T;calls+=B*n*T
  if (u+1)% (100 if smoke else 1000)==0: print('train',seed,arch,u+1,'loss',round(np.mean(losses[-100:]),4),'whole',round(np.mean(counts[-100:])/B,4),'elapsed',round(time.time()-start,1),flush=True)
 m.eval();raw={};res=evaluate(m,dev,z,cf,raw);ok=qualify(res)
 report=dict(seed=seed,arch=arch,params=sum(p.numel() for p in m.parameters()),steps=steps,batch=B,examples=B*steps,logical_attention_pair_ticks=work,logical_node_ticks=calls,training_identity_sha=train_hash.hexdigest(),runtime=time.time()-start,final_hash=sh(m),native=res,qualified=ok,torch=torch.__version__,device=str(dev),train_objective='terminal-label CE, not terminal RL',precision='fp32')
 print('qualified',seed,arch,ok,[(k,v.get('whole',v.get('both'))) for k,v in res.items()],flush=True)
 np.savez_compressed(out/'native.npz',**raw,train_identity=np.asarray(all_ids),train_loss=np.asarray(losses),train_whole=np.asarray(counts))
 torch.save({'model':m.state_dict(),'model_hash':sh(m)},out/'final.pt')
 if ok and not smoke:
  ev={}
  for n in (32,64,128):
   for p in (4,8,16,32,64):
    if p>n//2:continue
    key=f'{n}-{p}-cycle';ev[key]=bank(n,p,'cycle',128,991000+100*n+p)
  raw={};cc=cfb(64,32,128,991911);ood=evaluate(m,dev,ev,cc,raw)
  report['ood']=ood
  # Record actual intermediate readouts under the same loop schedule; no targets during training.
  for p in (16,32):
   key=f'64-{p}-cycle';ids,f,y=ev[key];raw[key+'_trace']=pred(m,ids[:8],f[:8],p,dev,trace=True)
  small=all(ood[f'64-{p}-cycle']['whole']>=.95*128 for p in (16,32)) and ood['cf']['both']>=.95*ood['cf']['n']
  report['small_moonshot']=small
  if small:
   ids,f,y=bank(1024,256,'cycle',128,992000);pa=pred(m,ids,f,256,dev,bs=2);raw.update(large_ids=ids,large_f=f,large_y=y,large_pred=pa);report['large']=dict(n=128,whole=int((pa==y).all(1).sum()),nodes=int((pa==y).sum()),loops=8)
  np.savez_compressed(out/'ood.npz',**raw)
 (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
 return report

def main():
 a=argparse.ArgumentParser();a.add_argument('--seed',type=int,required=True);a.add_argument('--arch',choices=['static-key','dynamic-key'],required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--steps',type=int,default=UPDATES);a.add_argument('--device',default='cpu');a.add_argument('--smoke',action='store_true');a=a.parse_args()
 torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.manual_seed(a.seed);np.random.seed(a.seed);torch.use_deterministic_algorithms(True);dev=torch.device(a.device)
 a.out.mkdir(parents=True,exist_ok=True);m=Model(a.arch).to(dev);(a.out/'initial_sha.txt').write_text(sh(m)+'\n')
 train(m,dev,a.seed,a.arch,a.steps,a.out,a.smoke)
if __name__=='__main__':main()
