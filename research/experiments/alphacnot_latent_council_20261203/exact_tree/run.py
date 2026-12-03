import argparse,copy,hashlib,importlib.util,json,time,os,itertools
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.func import functional_call
HERE=Path(__file__).resolve().parent
BASE=HERE.parent.parent/'ut_frontier_pilot'
C=16;K=3;B=16;G=8;UPDATES=128;LR=1e-4
spec=importlib.util.spec_from_file_location('pointerbase',BASE/'run.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
def configure():
 torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)

class Model(nn.Module):
 def __init__(self,seed):
  super().__init__()
  self.core=base.Model('static')
  self.core.load_state_dict(torch.load(BASE/f'results/prefix-static-{seed}-ce.pt',map_location='cpu',weights_only=True)['model'],strict=True)
  self.route=nn.Linear(self.core.d,K)
  self.codes=nn.Parameter(torch.zeros(K,self.core.d))
  gen=torch.Generator().manual_seed(17700+seed)
  with torch.no_grad():
   self.route.weight.copy_(.02*torch.randn(self.route.weight.shape,generator=gen));self.route.bias.zero_()
   v=torch.randn(self.codes.shape,generator=gen);v-=v.mean(0);v*=.45/v.square().mean().sqrt();self.codes.copy_(v)
 def encode(self,x):
  e=self.core.enc(x);return e[:,:1],e[:,1:]
 def route_logp(self,q,temp=1):
  return (self.route(self.core.final(q[:,0]))/temp).log_softmax(-1)
 def step(self,q,rows,code,params=None):
  v=q+self.codes[code][:,None,:];args=(v,torch.cat((v,rows),1))
  return self.core.block(*args) if params is None else functional_call(self.core.block,params,args)
 def out(self,q):return self.core.out(self.core.final(q[:,0]))
 def rollout(self,x,h,temp,uniforms=None,forced=None,greedy=False,block_overrides=None):
  q,rows=self.encode(x);lps=[];native=[];acts=[]
  for t in range(h):
   lp=self.route_logp(q,temp);lpn=self.route_logp(q)
   if forced is not None:a=forced[:,t]
   elif greedy:a=lp.argmax(-1)
   else:a=(uniforms[:,t,None]>lp.detach().exp().cumsum(-1)).sum(-1).clamp_max(K-1)
   lps.append(lp.gather(1,a[:,None]).squeeze(1));native.append(lpn.gather(1,a[:,None]).squeeze(1));acts.append(a)
   q=self.step(q,rows,a,None if block_overrides is None else block_overrides[t])
  lp=self.out(q).log_softmax(-1)
  if forced is not None:a=forced[:,h]
  elif greedy:a=lp.argmax(-1)
  else:a=(uniforms[:,h,None]>lp.detach().exp().cumsum(-1)).sum(-1).clamp_max(C-1)
  lps.append(lp.gather(1,a[:,None]).squeeze(1));native.append(lps[-1]);acts.append(a)
  return torch.stack(acts,1),torch.stack(lps,1),torch.stack(native,1)
 def tree(self,x,y,h,temp=1,overrides=None):
  q,rows=self.encode(x);n=len(x);p=[torch.ones(n,1,device=x.device)];cond=[];prefix=1
  for t in range(h):
   lp=self.route_logp(q,temp).exp().reshape(n,prefix,K);cond.append(lp)
   p.append((p[-1][...,None]*lp).reshape(n,prefix*K))
   q=q.repeat_interleave(K,0);rows=rows.repeat_interleave(K,0)
   a=torch.arange(K,device=x.device).repeat(n*prefix)
   q=self.step(q,rows,a,None if overrides is None else overrides[t]);prefix*=K
  ans=self.out(q).softmax(-1).reshape(n,prefix,C)
  Q=[None]*(h+1);Q[h]=ans.gather(-1,y[:,None,None].expand(n,prefix,1)).squeeze(-1)
  for t in reversed(range(h)):Q[t]=(Q[t+1].reshape(n,K**t,K)*cond[t]).sum(-1)
  mix=(ans*p[-1][...,None]).sum(1)
  return p,Q,cond,mix

def digest_model(m):
 h=hashlib.sha256()
 for k,v in sorted(m.state_dict().items()):
  h.update(k.encode());h.update(v.detach().cpu().contiguous().numpy().tobytes())
 return h.hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def to(x):return torch.from_numpy(np.asarray(x))
def ids(x,h):
 keys=x[:,1:,:C].argmax(-1);vals=x[:,1:,C:2*C].argmax(-1);s=x[:,0,:C].argmax(-1)
 return [bytes([h,len(keys[i]),int(s[i])]+[z for pair in sorted(zip(keys[i].tolist(),vals[i].tolist())) for z in pair]) for i in range(len(x))]
def bank(seed,n,h,N,single=False):
 x,f,s=base.tables(np.random.default_rng(seed),N,n,single);y=base.target(f,s,h);assert np.array_equal(y,base.oracle(x,h));return x,y
def cf(seed,N=256,h=4,n=8):
 rng=np.random.default_rng(seed);x,f,s=base.tables(rng,N,n,True);y=base.target(f,s,h);z=x.copy();ff=f.copy()
 for i in range(N):
  j,k=rng.choice(n,2,replace=False)+1;z[i,[j,k],C:2*C]=z[i,[k,j],C:2*C];a,b=z[i,[j,k],:C].argmax(1);ff[i,[a,b]]=ff[i,[b,a]]
 yy=base.target(ff,s,h);mask=y!=yy
 assert np.array_equal(base.oracle(x,h),y);assert np.array_equal(base.oracle(z,h),yy)
 return x[mask],y[mask],z[mask],yy[mask]
def pack(t,h):
 out=np.full((t[0].shape[0],sum(K**j for j in range(5))),np.nan,dtype=np.float32)
 for j,u in enumerate(t):
  start=sum(K**k for k in range(j));out[:,start:start+K**j]=u.detach().cpu().numpy()
 return out
def at(packed,depth,path):return packed[sum(K**k for k in range(depth))+path]

@torch.no_grad()
def metrics(m,x,y,h,exact=True):
 x=to(x);y=to(y);us=torch.rand((len(x)*8,h+1),generator=torch.Generator().manual_seed(5489));greedy=m.rollout(x,h,1,greedy=True)[0][:,-1]
 sample=m.rollout(x.repeat_interleave(8,0),h,1,uniforms=us)[0][:,-1].reshape(-1,8)
 res=dict(n=len(y),greedy=int((greedy==y).sum()),sample_correct=int((sample==y[:,None]).sum()),sample_n=sample.numel())
 if exact:
  allq=[];spreads=[];expected=[]
  for xb,yb in zip(x.split(16),y.split(16)):
   p,Q,c,mix=m.tree(xb,yb,h);s=torch.stack([q.reshape(len(xb),K**j,K).amax(-1).sub(q.reshape(len(xb),K**j,K).amin(-1)).amax(-1) for j,q in enumerate(Q[1:])],1).amax(1)
   spreads.extend(s.tolist());allq.extend(Q[0][:,0].tolist());expected.extend((mix.argmax(-1)==yb).tolist())
  res.update(exact_q=float(np.mean(allq)),mixture_greedy=int(sum(expected)),branch_spread20=int((np.asarray(spreads)>=.2).sum()),q_raw=allq,spread_raw=spreads)
 return res
def evaluate(m,qualification=False):
 cases=[(8,h,False,128,(982230 if qualification else 992230)+h) for h in (1,2,3,4)]
 if not qualification:cases += [(16,h,True,128,999130+h) for h in (4,6,11,15)]
 out={}
 for n,h,s,N,seed in cases:
  x,y=bank(seed,n,h,N,s);out[f'{n}-{h}-{s}']=metrics(m,x,y,h,h<=4)
 ch=4 if qualification else 11;cn=8 if qualification else 16;x,y,z,yy=cf(982853 if qualification else 994853,256,ch,cn)
 with torch.no_grad():
  a=m.rollout(to(x),ch,1,greedy=True)[0][:,-1].numpy();b=m.rollout(to(z),ch,1,greedy=True)[0][:,-1].numpy()
 out['cf']=dict(n=len(y),both=int(((a==y)&(b==yy)).sum()),first=int((a==y).sum()),second=int((b==yy).sum()),changed=int((a!=b).sum()));return out
def exclusions():
 s=set()
 for qual in (True,False):
  for h in (1,2,3,4):
   x,y=bank((982230 if qual else 992230)+h,8,h,128);s.update(ids(x,h))
  if qual:
   x,y,z,yy=cf(982853,256,4,8);s.update(ids(x,4));s.update(ids(z,4))
 return s
def train(m,seed,temp,output):
 start=time.time();opt=torch.optim.AdamW(m.parameters(),lr=LR);dr=np.random.default_rng(32200+seed);ar=np.random.default_rng(34200+seed);seen=exclusions();rec=[]
 for update in range(UPDATES):
  h=int(dr.integers(1,5));x,y=bank(int(dr.integers(1,2**31)),8,h,B)
  while set(ids(x,h))&seen or len(set(ids(x,h)))!=B:x,y=bank(int(dr.integers(1,2**31)),8,h,B)
  seen.update(ids(x,h));xx=to(x);yy=to(y);batch=xx.repeat_interleave(G,0);lab=yy.repeat_interleave(G);u=ar.random((B*G,h+1),dtype=np.float32)
  with torch.no_grad():
   pre_p,pre_Q,_,_=m.tree(xx,yy,h);pre_p=pack(pre_p,h);pre_Q=pack(pre_Q,h)
  actions,lp,lp1=m.rollout(batch,h,temp,uniforms=to(u));reward=actions[:,-1].eq(lab).float().reshape(B,G)
  adv=(reward-reward.mean(1,keepdims=True))/(reward.std(1,unbiased=False,keepdims=True)+1e-8);w=adv.flatten();loss=-(w*lp.sum(-1)).mean();opt.zero_grad(set_to_none=True);loss.backward();opt.step()
  with torch.no_grad():
   post_p,post_Q,_,_=m.tree(xx,yy,h);post_p=pack(post_p,h);post_Q=pack(post_Q,h)
  pad=lambda a,fill:np.pad(a.detach().numpy(),((0,0),(0,5-a.shape[1])),constant_values=fill)
  rec.append(dict(h=np.int64(h),x=x,y=y,actions=pad(actions,-1),lp=pad(lp,np.nan),lp1=pad(lp1,np.nan),reward=reward.numpy(),adv=adv.numpy(),pre_p=pre_p,pre_Q=pre_Q,post_p=post_p,post_Q=post_Q,loss=np.float32(loss.item()),hash=digest_model(m),u=np.pad(u,((0,0),(0,5-u.shape[1])),constant_values=np.nan)))
  if (update+1)%32==0:print('train',seed,temp,update+1,'q',round(float(post_Q[:,0].mean()),4),'elapsed',round(time.time()-start,1),flush=True)
 np.savez_compressed(output/'train.npz',**{k:np.asarray([r[k] for r in rec]) for k in rec[0]});torch.save({'model':m.state_dict(),'opt':opt.state_dict(),'model_hash':digest_model(m)},output/'final.pt')
 r=dict(seed=seed,temp=temp,steps=UPDATES,proposals=B*G*UPDATES,logical_rollout_core_ticks=int(sum(r['h'] for r in rec)*B*G),logical_tree_core_ticks=int(sum(sum(K**j for j in range(1,r['h']+1))*B*2 for r in rec)),mixed_groups=int(sum(np.count_nonzero((r['reward'].sum(1)>0)&(r['reward'].sum(1)<G)) for r in rec)),successful_rollouts=int(sum(r['reward'].sum() for r in rec)),runtime=time.time()-start,final=digest_model(m),eval=evaluate(m));(output/'summary.json').write_text(json.dumps(r,indent=2)+'\n');return r
def main():
 pa=argparse.ArgumentParser();pa.add_argument('--seed',type=int,required=True);pa.add_argument('--out',type=Path,required=True);pa.add_argument('--qual-only',action='store_true');a=pa.parse_args();configure();torch.manual_seed(a.seed);out=a.out;out.mkdir(parents=True,exist_ok=True)
 m=Model(a.seed);q=evaluate(m,True);p=q['8-1-False'];f=q['8-4-False'];c=q['cf'];qualified=p['greedy']/p['n']>=.85 and f['greedy']/f['n']>=.7 and c['both']/c['n']>=.6 and f['branch_spread20']/f['n']>=.05
 qr=dict(seed=a.seed,qualified=qualified,params=sum(p.numel() for p in m.parameters()),base_source_sha=sha(BASE/f'results/prefix-static-{a.seed}-ce.pt'),model_hash=digest_model(m),torch=torch.__version__,python=os.sys.version,qualification=q)
 (out/'qualification.json').write_text(json.dumps(qr,indent=2)+'\n');torch.save({'model':m.state_dict(),'model_hash':digest_model(m)},out/'initial.pt')
 print('qual',a.seed,qualified,'hop1',p['greedy'],'hop4',f['greedy'],'cf',c['both'],c['n'],'spread',f['branch_spread20'],flush=True)
 if qualified and not a.qual_only:
  (out/'frozen_eval.json').write_text(json.dumps(evaluate(m),indent=2)+'\n')
  for temp in (1,2):
   od=out/f'T{temp}';od.mkdir(exist_ok=True);train(copy.deepcopy(m),a.seed,temp,od)
if __name__=='__main__':main()
