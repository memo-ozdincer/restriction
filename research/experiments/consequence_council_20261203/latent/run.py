import os,sys,time,argparse,json,copy,hashlib,math
from pathlib import Path
import numpy as np
import torch
from torch.nn import functional as F
from model_source import Model,HEADS,xbits,sh
from fast_decoder import decode as margin_decode
def score_swap(z):
 a=margin_decode(z);r=np.arange(len(a))
 for _ in range(8):
  q=z[:,a].astype(np.float64);dia=q[r,r];g=q+q.T-dia[:,None]-dia[None,:];np.fill_diagonal(g,-np.inf);i,j=np.unravel_index(g.argmax(),g.shape)
  if g[i,j]<=1e-8:break
  a[i],a[j]=a[j],a[i]
 return a
def gen(seed,b,n,L):
 r=np.random.default_rng(seed); ids=r.choice(1024,n,replace=False)
 f=np.argsort(r.random((b,L,n)),axis=-1)
 ids=np.broadcast_to(ids,(b,n)).copy()
 y=np.broadcast_to(np.arange(n),(b,n)).copy()
 for t in range(L):y=np.take_along_axis(f[:,t],y,1)
 x=np.stack([xbits(ids,f[:,t]) for t in range(L)],1)
 return ids,f,y,x

def compose(m,h,nxt):
 block=m.block; a=block.n1(h);ks=block.nk(m.key(nxt[...,:10])); v=block.n1(m.e(nxt));b,n,d=h.shape
 def s(x):return x.reshape(b,n,HEADS,d//HEADS).transpose(1,2)
 out=F.scaled_dot_product_attention(s(block.q(a)),s(block.k(ks)),s(block.v(v))).transpose(1,2).reshape(b,n,d)
 h=h+block.o(out);return h+block.ff(block.n2(h))

def read(m,h,x):return m.logits(h,m.key(x[...,:10]))
def exchange(z,rng):
 # Same physical source row AND same predicted destination under model's own current readout.
 c,p=z.detach().softmax(-1).max(-1); B,N=p.shape
 p=p.cpu().numpy();c=c.cpu().numpy();partners=np.broadcast_to(np.arange(B)[:,None],(B,N)).copy()
 for j in range(N):
  for k in np.unique(p[:,j]):
   ix=np.where((p[:,j]==k)&(c[:,j]>=.8))[0]
   if len(ix)<2:continue
   rng.shuffle(ix); use=rng.random(len(ix))<.5;partners[ix[use],j]=np.roll(ix,1)[use]
 return partners,c,p
def forward(m,x,mode='native',seed=0,trace=False):
 b,L,n,d=x.shape;h=m.e(x[:,0]);r=np.random.default_rng(seed);rs=[];stats=[];z=None
 if mode.startswith('discrete') or trace:rs.append(read(m,h,x[:,0]).argmax(-1).detach().cpu().numpy())
 for t in range(1,L):
  h=compose(m,h,x[:,t]);z=read(m,h,x[:,0])
  if trace:rs.append(z.argmax(-1).detach().cpu().numpy())
  if t==L-1:break
  if mode in ('native_train','exchange'):
   partner,c,p=exchange(z,r)
   changed=(partner!=np.arange(b)[:,None]);stats.append((int(changed.sum()),float(c[changed].sum()),partner.copy(),p.copy(),c.copy()))
   if mode=='exchange':
    h=h[torch.from_numpy(partner).to(h.device),torch.arange(n,device=h.device)[None,:]]
  elif mode.startswith('discrete'):
   p=z.argmax(-1) if mode=='discrete' else torch.from_numpy(np.stack([score_swap(v) for v in z.detach().cpu().numpy()])).to(z.device)
   key=x[:,0,:,:10];v=key.gather(1,p[...,None].expand(-1,-1,10))
   h=m.e(torch.cat((key,v),-1))
 if z is None:z=read(m,h,x[:,0])
 return z,rs,stats

def train(m,opt,seedbegin,steps,phase,device,out,K=32):
 m.train();trace=[];samples=[];t0=time.time()
 for u in range(seedbegin,seedbegin+steps):
  ids,f,y,a=gen(730000+u,64,16,4)
  x=torch.from_numpy(a).to(device);yy=torch.from_numpy(y).to(device)
  z,_,stats=forward(m,x,phase,seed=180000+u)
  logp=z.log_softmax(-1);prob=logp.detach().exp()
  rng=np.random.default_rng(310000+u)
  uniforms=torch.tensor(rng.random((64,16,K)),device=device,dtype=z.dtype)
  # Same uniforms across branches; terminal-label verifier used only for reward.
  acts=torch.searchsorted(prob.cumsum(-1).contiguous(),uniforms.contiguous()).clamp_max(15)
  reward=(acts==yy[...,None]).float();adv=reward-reward.mean(-1,keepdim=True)
  loss=-(logp.gather(-1,acts)*adv).mean()
  opt.zero_grad(set_to_none=True);loss.backward();opt.step()
  trace.append([u,float(loss),int(reward.sum()),int(((reward.sum(-1)>0)&(reward.sum(-1)<K)).sum()),int((prob.argmax(-1)==yy).sum()),sum(s[0] for s in stats)])
  if u%100==0:
   # exact row mapping and model-owned matching before optimizer; full RNG seeds make replay possible
   samples.append(dict(u=u,ids=ids[0].tolist(),f=f.tolist(),y=y.tolist(),pred=prob.argmax(-1).cpu().tolist(),swap=[dict(partner=s[2].tolist(),pred=s[3].tolist(),confidence=s[4].tolist()) for s in stats],reward_count=reward.sum(-1).cpu().tolist()))
  if (u+1)%100==0:print(phase,u+1, np.mean(np.asarray(trace[-100:])[:,2:],0).round(2).tolist(),'sec',round(time.time()-t0,1),flush=True)
 np.savez_compressed(out/f'{phase}_{seedbegin}_trace.npz', trace=np.asarray(trace))
 (out/f'{phase}_{seedbegin}_samples.json').write_text(json.dumps(samples,separators=(',',':'))+'\n')
 return trace

@torch.no_grad()
def evaluate(m,device,out,name,large=False,frozen=False):
 m.eval();res={};raw={}
 panels=[(16,2),(16,4)] if frozen else [(n,L) for n in (16,64) for L in (4,8,16,32,64)]
 if large:panels+=[(256,64),(256,128)]
 for n,L in panels:
  B=64 if n<=64 else 16
  ids,f,y,a=gen(1010000+n*100+L,B,n,L)
  # Changed final primitive: swap two images at deterministic random source positions; always changes whole function.
  g=f.copy();g[:,-1,:2]=g[:,-1,1::-1];yy=np.broadcast_to(np.arange(n),(B,n)).copy()
  for t in range(L):yy=np.take_along_axis(g[:,t],yy,1)
  aa=np.stack([xbits(ids,g[:,t]) for t in range(L)],1);assert (y!=yy).any(1).all()
  key=f'{n}-{L}';r={};raw[key+'_ids']=ids;raw[key+'_f']=f;raw[key+'_g']=g;raw[key+'_y']=y;raw[key+'_yy']=yy
  for mode in ('native','discrete','discrete_swap'):
   preds=[];stages=[];swap_preds=[]
   for xx in (a,aa):
    pp=[];ss=[];ww=[]
    for i in range(0,B,8 if n>=256 else B):
     z,rs,_=forward(m,torch.from_numpy(xx[i:i+(8 if n>=256 else B)]).to(device),mode,trace=True)
     pp.append(z.argmax(-1).cpu().numpy());ss.append(np.stack(rs,axis=1));ww.append(np.stack([score_swap(v) for v in z.cpu().numpy()]))
    preds.append(np.concatenate(pp));stages.append(np.concatenate(ss));swap_preds.append(np.concatenate(ww))
   p,q=preds;ok=(p==y).all(1);oq=(q==yy).all(1)
   sp,sq=swap_preds;sa=(sp==y).all(1);sb=(sq==yy).all(1)
   r[mode]=dict(final_swap_exact=int(sa.sum()),final_swap_both=int((sa&sb).sum()),exact=int(ok.sum()),changed_exact=int(oq.sum()),both=int((ok&oq).sum()),rows=int((p==y).sum()),N=B,attention_pair_ticks=2*B*n*n*(L-1),inference_decoder_pairs=(2*B*n*n*(L-1) if mode.startswith('discrete') else 2*B*n*n))
   for k,v in zip(('pred','changed','stage','changedstage','swappred','swapchanged'),(p,q,*stages,*swap_preds)):raw[key+'_'+mode+'_'+k]=v
  res[key]=r;print(name,key, {k:[v['exact'],v['both']] for k,v in r.items()},flush=True)
 np.savez_compressed(out/f'{name}_eval.npz',**raw);(out/f'{name}_eval.json').write_text(json.dumps(res,indent=2)+'\n')
 return res

def main():
 a=argparse.ArgumentParser();a.add_argument('--checkpoint',required=True,type=Path);a.add_argument('--out',type=Path,required=True);a.add_argument('--warm',type=int,default=500);a.add_argument('--steps',type=int,default=2500);a.add_argument('--device',default='cuda');a.add_argument('--smoke',action='store_true');q=a.parse_args()
 q.out.mkdir(parents=True,exist_ok=True);torch.manual_seed(43);torch.set_num_threads(1);device=q.device
 model=Model('static-key').to(device);ck=torch.load(q.checkpoint,map_location='cpu',weights_only=True);model.load_state_dict(ck['model']);assert sh(model)==ck['model_hash']
 opt=torch.optim.AdamW(model.parameters(),lr=3e-4)
 meta=dict(device=device,torch=torch.__version__,initial_hash=sh(model),seed=43,steps=q.steps,warm=q.warm,batch=64,n=16,L=4,K=32,job=os.getenv('SLURM_JOB_ID'),start=time.time(),data_seed_base=730000,action_seed_base=310000,exchange_seed_base=180000)
 (q.out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n');evaluate(model,device,q.out,'frozen',frozen=True)
 train(model,opt,0,q.warm,'native_train',device,q.out)
 warm_m=copy.deepcopy(model.state_dict());warm_o=copy.deepcopy(opt.state_dict());torch.save({'model':warm_m,'optimizer':warm_o},q.out/'warm.pt')
 for phase in ('native_train','exchange'):
  model.load_state_dict(warm_m);opt.load_state_dict(copy.deepcopy(warm_o))
  train(model,opt,q.warm,q.steps,phase,device,q.out)
  torch.save({'model':model.state_dict(),'hash':sh(model)},q.out/f'{phase}.pt')
  evaluate(model,device,q.out,phase)
  if phase=='exchange':
   baseline=json.loads((q.out/'native_train_eval.json').read_text())
   rr=json.loads((q.out/'exchange_eval.json').read_text())
   r=rr['64-32']['native'];c=baseline['64-32']['native']
   if r['both']>=.8*r['N'] and r['exact']-c['exact']>=.2*r['N']:evaluate(model,device,q.out,phase+'_large',large=True)
 meta['finish']=time.time();(q.out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
if __name__=='__main__':main()
