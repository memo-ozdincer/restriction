import argparse,copy,hashlib,importlib.util,json,math,time
from pathlib import Path
import numpy as np
import torch
from torch.nn import functional as F
HERE=Path(__file__).resolve().parent;BASE=HERE.parent/'latent_pilot'
spec=importlib.util.spec_from_file_location('oldpointer',BASE/'run.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
B,G=32,128
STAGES=((3000,(4,),4,.90,.60,.50),(2000,(4,6),6,.95,.80,.70),(2000,(4,6,8),8,.95,.95,.90))
def gate_banks(n):
 z={}
 for p in (1,2):
  for kind in ('cycle','random'):
   key=f'{n}-{p}-{kind}';z[key]=r.bank(n,p,kind,128,641100+100*n+p+1000*(kind=='random'))
 cf=r.cfb(n,2,128,642100+100*n)
 return z,cf
def met(a,y):
 g=a==y;return dict(n=len(y),whole=int(g.all(1).sum()),nodes=int(g.sum()),total_nodes=int(g.size))
@torch.no_grad()
def qualify_eval(m,n,p1g,p2g,cfg):
 z,cf=gate_banks(n);ev={};raw={}
 for k,(ids,f,y) in z.items():
  p=int(k.split('-')[1]);a=r.pred(m,ids,f,p,torch.device('cpu'));ev[k]=met(a,y)
  for q,v in [('ids',ids),('f',f),('y',y),('pred',a)]:raw[k+'_'+q]=v
 ids,f,g,y,yy=cf;a=r.pred(m,ids,f,2,torch.device('cpu'));b=r.pred(m,ids,g,2,torch.device('cpu'));aa=(a==y).all(1);bb=(b==yy).all(1);ev['cf']=dict(n=len(y),first=int(aa.sum()),second=int(bb.sum()),both=int((aa&bb).sum()))
 for q,v in [('ids',ids),('f',f),('g',g),('y',y),('yy',yy),('a',a),('b',b)]:raw['cf_'+q]=v
 ok=all(ev[f'{n}-1-{kind}']['whole']>=p1g*128 and ev[f'{n}-2-{kind}']['whole']>=p2g*128 for kind in ('cycle','random')) and ev['cf']['both']>=cfg*ev['cf']['n']
 return ok,ev,raw
def exclude():
 s=set()
 for n in (4,6,8):
  z,cf=gate_banks(n)
  for k,(ids,f,y) in z.items():s.update(r.digest(ids,f,int(k.split('-')[1])))
  for f in [cf[1],cf[2]]:s.update(r.digest(cf[0],f,2))
 return s
def rl_loss(logits,y,uniforms,check=False):
 n=logits.shape[1];lp=logits.log_softmax(-1)
 with torch.no_grad():
  c=lp.detach().exp().cumsum(-1);acts=(uniforms[...,None]>c[:,None]).sum(-1).clamp_max(n-1)
  # Terminal map verifier only: no row reward.
  rew=(acts==y[:,None]).all(-1).float()
  adv=(rew-rew.mean(1,keepdims=True))/(rew.std(1,unbiased=False,keepdims=True)+1e-8)
  coeff=torch.zeros_like(lp)
  coeff.scatter_add_(2,acts.transpose(1,2),adv[:,None,:].expand(-1,n,-1))
 loss=-(coeff*lp).sum()/(B*G)
 if check:
  direct=-(adv*lp[:,None].expand(-1,G,-1,-1).gather(-1,acts[...,None]).squeeze(-1).sum(-1)).mean()
  assert torch.allclose(loss,direct,atol=1e-6),(loss,direct)
  a=torch.autograd.grad(loss,logits,retain_graph=True)[0];b=torch.autograd.grad(direct,logits,retain_graph=True)[0];assert torch.allclose(a,b,atol=2e-7,rtol=1e-4),(a-b).abs().max()
 return loss,acts,rew,adv
def collision_decode(logits):
 # Frozen inference-only, no label. Same unique-column/margin residual principle as root reuse_collision.
 n=len(logits);a=logits.argmax(-1);c=np.bincount(a,minlength=n);rows=np.flatnonzero(c[a]!=1);cols=np.flatnonzero(c!=1);assert len(rows)==len(cols);d=a.copy();rr=rows.copy();cc=cols.copy()
 while len(rr):
  v=logits[np.ix_(rr,cc)];j=v.argmax(-1)
  if len(cc)==1:i=0
  else:
   vv=np.partition(v,-2,axis=1)[:,-2:];i=int((vv[:,-1]-vv[:,-2]).argmax())
  d[rr[i]]=cc[j[i]];rr=np.delete(rr,i);cc=np.delete(cc,j[i])
 assert len(np.unique(d))==n;return d
@torch.no_grad()
def predict(m,ids,f,p,mode):
 T=int(math.log2(p));n=f.shape[1];bs=min(16,4096//n);out=[]
 for i in range(0,len(ids),bs):
  ii=ids[i:i+bs];ff=f[i:i+bs];h=m(torch.from_numpy(r.xbits(ii,ff)),0).numpy()
  if mode=='native':
   out.append(m(torch.from_numpy(r.xbits(ii,ff)),T,trace=True).argmax(-1).numpy());continue
  g=h.argmax(-1) if mode=='greedy_refresh' else np.asarray([collision_decode(z) for z in h]);q=[g.copy()]
  for _ in range(T):
   h=m(torch.from_numpy(r.xbits(ii,g)),1).numpy();g=h.argmax(-1) if mode=='greedy_refresh' else np.asarray([collision_decode(z) for z in h]);q.append(g.copy())
  out.append(np.stack(q,1))
 return np.concatenate(out)
def scale(m,out):
 results={};raw={}
 for mode in ('native','greedy_refresh','collision_refresh'):
  ev={}
  def one(n,p):
   for kind in ('cycle','random'):
    key=f'{n}-{p}-{kind}';ids,f,y=r.bank(n,p,kind,128,651100+100*n+p+1000*(kind=='random'));a=predict(m,ids,f,p,mode);ev[key]=met(a[:,-1],y);raw[mode+'_'+key+'_trace']=a
    if mode=='native':
     for k,v in [('ids',ids),('f',f),('y',y)]:raw[key+'_'+k]=v
   ids,f,g,y,yy=r.cfb(n,p,128,652100+100*n+p);a=predict(m,ids,f,p,mode);b=predict(m,ids,g,p,mode);ga=(a[:,-1]==y).all(1);gb=(b[:,-1]==yy).all(1);key=f'{n}-{p}-cf';ev[key]=dict(n=len(y),both=int((ga&gb).sum()),first=int(ga.sum()),second=int(gb.sum()));raw[mode+'_'+key+'_a']=a;raw[mode+'_'+key+'_b']=b
   if mode=='native':
    for k,v in [('ids',ids),('f',f),('g',g),('y',y),('yy',yy)]:raw[key+'_'+k]=v
  for n,p in [(16,2),(32,2),(64,2),(64,16),(64,32)]:one(n,p)
  gate=all(ev[f'64-32-{kind}']['whole']>=.95*128 for kind in ('cycle','random')) and ev['64-32-cf']['both']>=.95*ev['64-32-cf']['n']
  if gate:
   one(256,128)
   gate256=all(ev[f'256-128-{kind}']['whole']>=.95*128 for kind in ('cycle','random')) and ev['256-128-cf']['both']>=.95*ev['256-128-cf']['n']
   if gate256:one(1024,256)
  results[mode]=dict(gate=gate,banks=ev)
 (out/'scale.json').write_text(json.dumps(results,indent=2)+'\n');np.savez_compressed(out/'scale.npz',**raw)
 return results
def train(seed,mode,out):
 torch.manual_seed(seed);m=r.Model('static-key');init=r.sh(m);opt=torch.optim.AdamW(m.parameters(),lr=.001);rng=np.random.default_rng(770100+seed);ar=np.random.default_rng(770200+seed);ex=exclude();reports=[];traces=[];stage_raw={}
 for sid,(steps,ns,n,p1g,p2g,cfg) in enumerate(STAGES,1):
  h=hashlib.sha256();acthash=hashlib.sha256();rew_hash=hashlib.sha256();rec=[];mixed=succ=0;work=nodes=0;start=time.time()
  for u in range(steps):
   ntrain=int(rng.choice(ns));p=int(rng.choice((1,2)));ids,f,y=r.gen(rng,B,ntrain,p);hs=r.digest(ids,f,p)
   while set(hs)&ex:ids,f,y=r.gen(rng,B,ntrain,p);hs=r.digest(ids,f,p)
   h.update(b''.join(hs));x=torch.from_numpy(r.xbits(ids,f));yy=torch.from_numpy(y);T=int(math.log2(p));logits=m(x,T)
   with torch.no_grad():g=logits.argmax(-1).eq(yy).all(1);expected=logits.log_softmax(-1).gather(-1,yy[...,None]).squeeze(-1).sum(-1).exp()
   if mode=='sampled_rl':
    uniform=torch.from_numpy(ar.random((B,G,ntrain),dtype=np.float32));loss,acts,reward,adv=rl_loss(logits,yy,uniform,check=u==0)
    re=reward.numpy().astype(np.uint8);act=acts.numpy().astype(np.uint8);acthash.update(act.tobytes());rew_hash.update(re.tobytes());ms=int(((reward.sum(1)>0)&(reward.sum(1)<G)).sum());sc=int(reward.sum());mixed+=ms;succ+=sc
    if u%100==0 or u==steps-1:
     k=f's{sid}_u{u}'
     for q,v in [('ids',ids),('f',f),('y',y),('actions',act),('reward',re),('adv',adv.numpy()),('logits',logits.detach().numpy()),('uniform',uniform.numpy())]:stage_raw[k+'_'+q]=v
   elif mode=='ce':loss=F.cross_entropy(logits.reshape(-1,ntrain),yy.flatten());ms=sc=0
   else:loss=-logits.log_softmax(-1).gather(-1,yy[...,None]).squeeze(-1).sum(-1).exp().mean();ms=sc=0
   opt.zero_grad(set_to_none=True);loss.backward();opt.step();rec.append([float(loss.detach()),int(g.sum()),float(expected.mean()),ms,sc,ntrain,p]);work+=B*ntrain*ntrain*T;nodes+=B*ntrain*T
   if (u+1)%500==0:print(seed,mode,'stage',sid,u+1,'greedy',round(np.mean([v[1] for v in rec[-100:]])/B,3),'expected',round(np.mean([v[2] for v in rec[-100:]]),4),'mixed',mixed,'success',succ,'seconds',round(time.time()-start,1),flush=True)
  ok,ev,raw=qualify_eval(m,n,p1g,p2g,cfg);np.savez_compressed(out/f'stage{sid}_eval.npz',**raw);torch.save({'model':m.state_dict(),'model_hash':r.sh(m)},out/f'stage{sid}.pt')
  stage=dict(stage=sid,steps=steps,roots=B*steps,proposal_maps=B*G*steps if mode=='sampled_rl' else 0,mixed_groups=mixed,verified_successes=succ,block_node_ticks=nodes,attention_pair_ticks=work,train_sha=h.hexdigest(),action_sha=acthash.hexdigest(),reward_sha=rew_hash.hexdigest(),native=ev,qualified=ok,model_sha=r.sh(m),runtime_s=time.time()-start)
  reports.append(stage);traces.extend([[sid]+v for v in rec])
  print('gate',seed,mode,sid,ok,[(k,v.get('whole',v.get('both'))) for k,v in ev.items()],flush=True)
  if not ok:break
 full=len(reports)==3 and reports[-1]['qualified'];result=dict(seed=seed,mode=mode,params=sum(p.numel() for p in m.parameters()),init_sha=init,stages=reports,final_qualified=full,torch=torch.__version__)
 np.savez_compressed(out/'train_trace.npz',trace=np.asarray(traces),**stage_raw)
 (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
 if full:
  m.eval();scale(m,out)
def main():
 a=argparse.ArgumentParser();a.add_argument('--seed',type=int,required=True);a.add_argument('--mode',choices=['sampled_rl','ce','expected'],required=True);a.add_argument('--out',type=Path,required=True);a=a.parse_args();torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);a.out.mkdir(parents=True,exist_ok=True);train(a.seed,a.mode,a.out)
if __name__=='__main__':main()
