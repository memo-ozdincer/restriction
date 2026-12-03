import argparse, copy, hashlib, json, math, time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
K=10; D=64; B=128; G=64
TABLE=np.stack([np.random.default_rng(15111+i).permutation(4) for i in range(8)])
def bits(a): return (2*((a[...,None]>>np.arange(K))&1)-1).astype('float32')
def gen(rng,b,n,T,change=False):
 ids=np.stack([rng.choice(1024,n,replace=False) for _ in range(b)])
 nxt=rng.integers(n,size=(b,n,4)); ins=rng.integers(8,size=(b,n)); start=rng.integers(n,size=b); st=rng.integers(4,size=b)
 def oracle(ii):
  a,s=start.copy(),st.copy(); path=[np.stack((a,s),-1)]
  for _ in range(T):
   s=TABLE[ii[np.arange(b),a],s]; a=nxt[np.arange(b),a,s];path.append(np.stack((a,s),-1))
  return np.stack(path,1)
 x=oracle(ins)
 if change:
  j=rng.integers(n,size=b); ins2=ins.copy();ins2[np.arange(b),j]=(ins2[np.arange(b),j]+rng.integers(1,8,size=b))%8
  return (ids,nxt,ins,start,st,x),(ids,nxt,ins2,start,st,oracle(ins2))
 return ids,nxt,ins,start,st,x
def encode(data,dev):
 ids,nxt,ins,start,st,path=data
 rec=np.concatenate((np.eye(8,dtype='float32')[ins], bits(ids[np.arange(len(ids))[:,None,None],nxt]).reshape(len(ids),ids.shape[1],4*K)),-1)
 a=torch.from_numpy(bits(ids[np.arange(len(ids)),start])).to(dev);ids=torch.from_numpy(bits(ids)).to(dev)
 return ids,torch.from_numpy(rec).to(dev),a,torch.from_numpy(st).to(dev),torch.from_numpy(path[:,-1,0]*4+path[:,-1,1]).to(dev)
class Access(nn.Module):
 def __init__(self,mode,source):
  super().__init__();self.mode=mode
  self.e=nn.Linear(20,64);self.key=nn.Linear(10,64);self.n1=nn.LayerNorm(64);self.nk=nn.LayerNorm(64);self.q=nn.Linear(64,16);self.k=nn.Linear(64,16)
  if mode in ('transplant','frozen'):
   p=torch.load(source,map_location='cpu',weights_only=True)['model']
   for dest,src in [('e','e'),('key','key'),('n1','block.n1'),('nk','block.nk'),('q','block.q'),('k','block.k')]:
    m=getattr(self,dest);w=p[src+'.weight'];b=p[src+'.bias']
    if dest in ('q','k'):w=w[48:64];b=b[48:64]
    m.load_state_dict({'weight':w,'bias':b})
  if mode in ('frozen','dot'):
   for p in self.parameters():p.requires_grad_(False)
 def keys(self,ids):return ids if self.mode=='dot' else self.k(self.nk(self.key(ids)))
 def score(self,anchor,a,keys):
  if self.mode=='dot':return torch.einsum('bi,bni->bn',a,keys)*2
  q=self.q(self.n1(self.e(torch.cat([anchor,a],-1))))
  return torch.einsum('bi,bni->bn',q,keys)/4
class Model(nn.Module):
 def __init__(self,mode,source):
  super().__init__();self.access=Access(mode,source);self.init=nn.Linear(4,D);self.r=nn.GRUCell(48+10,D);self.addr=nn.Linear(D,10);self.state=nn.Linear(D,4)
 def forward(self,ids,records,anchor,st,T,trace=False):
  h=torch.tanh(self.init(F.one_hot(st,4).float()));a=anchor;keys=self.access.keys(ids);tr=[]
  for _ in range(T):
   score=self.access.score(anchor,a,keys)
   rec=torch.einsum('bn,bnd->bd',score.softmax(-1),records)
   h=self.r(torch.cat([a,rec],-1),h);a=self.addr(h).tanh()
   if trace: tr.append(torch.stack((self.access.score(anchor,a,keys).argmax(-1),self.state(h).argmax(-1)),-1))
  la=self.access.score(anchor,a,keys);ls=self.state(h);out=(la[...,None]+ls[:,None,:]).flatten(1)
  return (out,torch.stack(tr,1)) if trace else out
def digest(m):
 h=hashlib.sha256()
 for k,v in sorted(m.state_dict().items()):h.update(k.encode());h.update(v.detach().cpu().numpy().tobytes())
 return h.hexdigest()
def run(args):
 d=args.out;d.mkdir(parents=True,exist_ok=True);torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.manual_seed(42);torch.use_deterministic_algorithms(True)
 dev=torch.device(args.device);m=Model(args.arm,args.source).to(dev);init=digest(m);opt=torch.optim.AdamW(m.parameters(),lr=.001)
 rng=np.random.default_rng(30021);ar=np.random.default_rng(30022);rows=[];raw={};datahash=hashlib.sha256();actions_hash=hashlib.sha256();start=time.time()
 for u in range(args.steps):
  data=gen(rng,B,4,3)
  for v in data[:-1]:datahash.update(v.tobytes())
  ids,rec,a,s,y=encode(data,dev);z=m(ids,rec,a,s,3);lp=z.log_softmax(-1)
  with torch.no_grad():q=lp.gather(-1,y[:,None]).exp().mean();greedy=(z.argmax(-1)==y).sum()
  if args.objective=='rl':
   uniform=torch.from_numpy(ar.random((B,G),dtype=np.float32)).to(dev)
   with torch.no_grad():
    act=(uniform[...,None]>lp.detach().exp().cumsum(-1)[:,None]).sum(-1).clamp_max(z.shape[-1]-1)
    reward=(act==y[:,None]).float();adv=(reward-reward.mean(1,keepdim=True))/(reward.std(1,unbiased=False,keepdim=True)+1e-8)
   loss=-(lp.gather(-1,act)*adv).mean();succ=int(reward.sum());mixed=int(((reward.sum(1)>0)&(reward.sum(1)<G)).sum());actions_hash.update(act.cpu().numpy().tobytes())
   if u%300==0 or u==args.steps-1:
    raw[f'u{u}_action']=act.cpu().numpy();raw[f'u{u}_reward']=reward.cpu().numpy();raw[f'u{u}_uniform']=uniform.cpu().numpy()
  else: loss=F.cross_entropy(z,y);succ=mixed=0
  opt.zero_grad(set_to_none=True);loss.backward();opt.step();rows.append([float(loss.detach()),float(q),int(greedy),succ,mixed])
  if u%300==0 or u==args.steps-1:
   for k,v in zip(('ids','nxt','ins','start','state','path'),data):raw[f'u{u}_{k}']=v
   raw[f'u{u}_logits']=z.detach().cpu().numpy()
  if (u+1)%1000==0:print(args.arm,args.objective,u+1,np.mean(rows[-100:],0).tolist(),time.time()-start,flush=True)
 m.eval();res={};evalraw={}
 with torch.no_grad():
  for n,T in [(4,3),(4,8),(4,16),(8,3),(8,8),(8,16),(16,8),(16,16),(64,32)]:
   if n>=16 and not (res["4_3"]["first"]>=.9*128 and res["4_3"]["both_changed"]>=.8*res["4_3"]["changed"]): continue
   bank=gen(np.random.default_rng(70000+100*n+T),128,n,T,True)
   ps=[];paths=[]
   for j,data in enumerate(bank):
    ids,rec,a,s,y=encode(data,dev);z,tr=m(ids,rec,a,s,T,True);p=z.argmax(-1).cpu().numpy();ps.append(p);paths.append(data[-1][:,-1,0]*4+data[-1][:,-1,1])
    for k,v in zip(('ids','nxt','ins','start','state','path'),data):evalraw[f'{n}_{T}_{j}_{k}']=v
    evalraw[f'{n}_{T}_{j}_pred']=p;evalraw[f'{n}_{T}_{j}_trace']=tr.cpu().numpy()
   changed=paths[0]!=paths[1];yes=[p==t for p,t in zip(ps,paths)];both=(yes[0]&yes[1]&changed)
   res[f'{n}_{T}']=dict(first=int(yes[0].sum()),second=int(yes[1].sum()),changed=int(changed.sum()),both_changed=int(both.sum()),n=128)
   print('eval',args.arm,args.objective,n,T,res[f'{n}_{T}'],flush=True)
 np.savez_compressed(d/'training.npz',rows=np.array(rows),**raw)
 np.savez_compressed(d/'eval.npz',**evalraw);torch.save(m.state_dict(),d/'final.pt')
 report=dict(arm=args.arm,objective=args.objective,steps=args.steps,batch=B,group=G,params=sum(p.numel() for p in m.parameters()),trainable=sum(p.numel() for p in m.parameters() if p.requires_grad),roots=B*args.steps,proposal_pairs=B*G*args.steps if args.objective=='rl' else 0,recurrence_calls=3*B*args.steps,attention_pairs=4*4*B*args.steps,active_params=sum(p.numel() for p in m.parameters())-(sum(p.numel() for p in m.access.parameters()) if args.arm=="dot" else 0),successful_proposals=sum(a[3] for a in rows),mixed_groups=sum(a[4] for a in rows),init_sha=init,final_sha=digest(m),data_sha=datahash.hexdigest(),action_sha=actions_hash.hexdigest(),table=TABLE.tolist(),torch=torch.__version__,runtime_s=time.time()-start,eval=res)
 (d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--arm',choices=['scratch','transplant','frozen','dot'],required=True);p.add_argument('--objective',choices=['rl','ce'],required=True);p.add_argument('--steps',type=int,default=6000);p.add_argument('--out',type=Path,required=True);p.add_argument('--source',type=Path,default=Path('source_head.pt'));p.add_argument('--device',default='cpu');run(p.parse_args())
