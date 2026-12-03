import sys,time,argparse,json,copy
from pathlib import Path
import numpy as np,torch
from torch.nn import functional as F
import run
from model_source import Model,xbits,sh
AGES=(1,2,3,4,8,12,16)
def donor_bank(m,ids,seed,device):
 B,N=ids.shape;rng=np.random.default_rng(seed);f=np.argsort(rng.random((B,16,N)),axis=-1)
 x=torch.from_numpy(np.stack([xbits(ids,f[:,t]) for t in range(16)],1)).to(device)
 with torch.no_grad():
  h=m.e(x[:,0]);d=[]
  for t in range(16):
   if t:h=run.compose(m,h,x[:,t])
   if t+1 in AGES:
    c,p=run.read(m,h,x[:,0]).softmax(-1).max(-1);d.append((h.detach(),c.cpu().numpy(),p.cpu().numpy()))
 return d
def donor_replace(h,z,bank,t,rng,mode):
 c,p=z.detach().softmax(-1).max(-1);c=c.cpu().numpy();p=p.cpu().numpy();B,N=p.shape
 pool=[AGES.index(t)] if mode=='same' else list(range(len(AGES)))
 ds=np.full((B,N),-1,int);ix=np.full((B,N),-1,int)
 for j in range(N):
  for k in np.unique(p[:,j]):
   recipient=np.where((p[:,j]==k)&(c[:,j]>=.8))[0]
   recipient=recipient[rng.random(len(recipient))<.5]
   if not len(recipient):continue
   # age chosen uniformly among eligible ages, then bank row uniformly. True state never inspected.
   valid=[(a,np.flatnonzero((bank[a][2][:,j]==k)&(bank[a][1][:,j]>=.8))) for a in pool]
   valid=[(a,r) for a,r in valid if len(r)]
   if not valid:continue
   q=rng.integers(len(valid),size=len(recipient))
   for vi in np.unique(q):
    a,r=valid[vi];rec=recipient[q==vi];ds[rec,j]=a;ix[rec,j]=rng.choice(r,size=len(rec))
 # Preserve gradient through untouched recipient rows; donor rows detached from long program.
 donor=torch.stack([q[0] for q in bank]);aa=torch.from_numpy(ds.clip(min=0)).to(h.device);ii=torch.from_numpy(ix.clip(min=0)).to(h.device)
 rep=donor[aa,ii,torch.arange(N,device=h.device)[None,:]]
 ok=torch.from_numpy(ds>=0).to(h.device);new=torch.where(ok[...,None],rep,h)
 counts=[int((ds==a).sum()) for a in range(len(AGES))]
 return new,counts,ds,ix,p,c
def forward(m,x,bank=None,mode='direct',seed=0):
 h=m.e(x[:,0]);out=[];rng=np.random.default_rng(seed)
 for t in range(1,x.shape[1]):
  h=run.compose(m,h,x[:,t])
  if t<x.shape[1]-1 and bank is not None:
   z=run.read(m,h,x[:,0]);h,*stats=donor_replace(h,z,bank,t+1,rng,mode);out.append(stats)
 return run.read(m,h,x[:,0]),out
def train(m,out,device,mode,steps):
 m.train();opt=torch.optim.AdamW(m.parameters(),lr=3e-4);tr=[];raw=[];start=time.monotonic()
 L=16 if mode=='direct' else 4
 for u in range(steps):
  s=3000+u;ids,f,y,a=run.gen(730000+s,64,16,L);x=torch.from_numpy(a).to(device);yy=torch.from_numpy(y).to(device)
  bank=None if mode=='direct' else donor_bank(m,ids,919000+s,device)
  z,stats=forward(m,x,bank,mode,seed=180000+s)
  logp=z.log_softmax(-1);prob=logp.detach().exp()
  uniforms=torch.tensor(np.random.default_rng(310000+s).random((64,16,32)),device=device,dtype=z.dtype)
  acts=torch.searchsorted(prob.cumsum(-1).contiguous(),uniforms.contiguous()).clamp_max(15)
  reward=(acts==yy[...,None]).float();adv=reward-reward.mean(-1,keepdim=True)
  loss=-(logp.gather(-1,acts)*adv).mean();opt.zero_grad(set_to_none=True);loss.backward();opt.step()
  counts=np.sum([q[0] for q in stats],axis=0).tolist() if stats else [0]*len(AGES)
  tr.append([s,float(loss.detach()),int(reward.sum()),int(((reward.sum(-1)>0)&(reward.sum(-1)<32)).sum()),int((prob.argmax(-1)==yy).sum()),*counts])
  if u%100==0:
   raw.append(dict(s=s,ids=ids[0].tolist(),f=f.tolist(),y=y.tolist(),pred=prob.argmax(-1).cpu().tolist(),donor_seed=919000+s,swaps=[dict(age=q[1].tolist(),donor=q[2].tolist(),recipient_pred=q[3].tolist(),confidence=q[4].tolist()) for q in stats]))
  if (u+1)%100==0:print(mode,u+1,np.asarray(tr[-100:])[:,2:].mean(0).round(2).tolist(),'sec',round(time.monotonic()-start,2),flush=True)
 np.savez_compressed(out/f'{mode}_trace.npz',trace=np.asarray(tr));(out/f'{mode}_raw.json').write_text(json.dumps(raw,separators=(',',':'))+'\n')
 return time.monotonic()-start
def main():
 p=argparse.ArgumentParser();p.add_argument('--checkpoint',required=True);p.add_argument('--out',required=True,type=Path);p.add_argument('--steps',default=1000,type=int);p.add_argument('--device',default='cuda');q=p.parse_args();q.out.mkdir(parents=True,exist_ok=True)
 torch.manual_seed(43);torch.set_num_threads(1);ck=torch.load(q.checkpoint,weights_only=True,map_location='cpu')
 m=Model('static-key').to(q.device);meta=dict(seed=43,steps=q.steps,device=q.device,torch=torch.__version__,initial_hash=ck['hash'],ages=AGES,arms={},start=time.time())
 for mode in ('same','cross','direct'):
  m.load_state_dict(ck['model']);assert sh(m)==ck['hash'];sec=train(m,q.out,q.device,mode,q.steps)
  torch.save({'model':m.state_dict(),'hash':sh(m)},q.out/f'{mode}.pt')
  r=run.evaluate(m,q.device,q.out,mode)
  meta['arms'][mode]=dict(seconds=sec,updates=q.steps,proposals=q.steps*64*16*32,train_forwards=q.steps*64*(3 if mode!='direct' else 15),donor_forwards=q.steps*64*(15 if mode!='direct' else 0))
  (q.out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
  if mode=='direct':
   a=json.loads((q.out/'same_eval.json').read_text())['64-32']['native'];b=json.loads((q.out/'cross_eval.json').read_text())['64-32']['native'];c=r['64-32']['native']
   if b['both']>=.8*b['N'] and b['exact']-a['exact']>=.2*b['N'] and b['exact']>=c['exact']:
    m.load_state_dict(torch.load(q.out/'cross.pt',weights_only=True,map_location='cpu')['model']);run.evaluate(m,q.device,q.out,'cross_large',large=True)
 meta['finish']=time.time();(q.out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
if __name__=='__main__':main()
