"""Frozen controller and equal-budget averaging controls."""
import sys,copy,json,hashlib,time,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import numpy as np, torch
from torch import nn
from torch.nn import functional as F
import base,soft_base as sb,run as r
ROOT=Path(__file__).resolve().parent.parent

def fresh_cf(n=16,h=11,N=512):
 rng=np.random.default_rng(2061399);x,f,s=base.tables(rng,N,n,True);z=x.copy();ff=f.copy()
 for i in range(N):
  j,k=rng.choice(n,2,replace=False)+1;z[i,[j,k],base.C:2*base.C]=z[i,[k,j],base.C:2*base.C];a,b=z[i,[j,k],:base.C].argmax(1);ff[i,[a,b]]=ff[i,[b,a]]
 y=base.target(f,s,h);yy=base.target(ff,s,h);mask=y!=yy
 assert np.array_equal(base.oracle(x,h),y) and np.array_equal(base.oracle(z,h),yy)
 return x[mask],y[mask],z[mask],yy[mask]
r.cfbank=fresh_cf

def banks():
 return {f'{n}-{h}-{k}':r.bank(n,h,k,512,2) for n,h,k in ((8,1,'random'),(8,2,'random'),(8,3,'random'),(8,4,'random'),(16,7,'long'),(16,11,'long'),(16,15,'long'),(16,11,'random'))}
def mean_models(ms):
 out=copy.deepcopy(ms[0]);out.load_state_dict({k:torch.stack([m.state_dict()[k] for m in ms]).mean(0) for k in out.state_dict()});return out

def phase_mean(m,ids=(0,1,2,3),kind='all'):
 o=base.Model('static');d=m.state_dict();z={}
 for k in o.state_dict():
  if not k.startswith('block.'):z[k]=d[k];continue
  names=[d[f'blocks.{i}.'+k[6:]] for i in ids]
  mat=names[0].ndim>1
  z[k]=torch.stack(names).mean(0) if kind=='all' or (kind=='matrix' and mat) or (kind=='vector' and not mat) else d['blocks.0.'+k[6:]]
 o.load_state_dict(z);return o

def scores(m,s=None):return {k:r.score(m,x,y,s) for k,(x,y) in banks().items()}|{'counterfactual':r.cfscore(m,s)}
def load_new(path):
 d=json.loads(path.read_text());m=base.Model('static') if d['mode']=='hard' else sb.Periodic(base.Model('static'));m.load_state_dict(torch.load(path.with_suffix('.pt'),map_location='cpu',weights_only=True));assert base.digest(m)==d['final'];return m,d

def averaging(a):
 t=time.time();m,opt,dr,ar,pr,rec=sb.load(a.seed,'hard');frozen=copy.deepcopy(m);cnt=base.counters();snap=[];loss=[]
 for i in range(600):
  h=int(dr.integers(1,5));base.update(m,opt,a.obj,h,dr,ar,pr,cnt)
  if (i+1)%150==0:snap.append(copy.deepcopy(m))
 # Exact same stream, with four optimizers all at same initial source checkpoint.
 reps=[];opts=[]
 for _ in range(4):
  q,o,dr2,ar2,pr2,_=sb.load(a.seed,'hard');reps.append(q);opts.append(o)
 cc=base.counters()
 for i in range(600):
  h=int(dr2.integers(1,5));j=i%4;base.update(reps[j],opts[j],a.obj,h,dr2,ar2,pr2,cc)
 c1,c2=base.seal(cnt),base.seal(cc)
 for k in ('updates','attempts','data_digest','noise_digest','action_digest','node_ticks','attention_pair_ticks'):assert c1[k]==c2[k]
 # Link new phase endpoint to prior exact hard control; current hard independent replay should agree bitwise.
 mm,d=load_new(ROOT/'phase_results'/f'{a.seed}-{a.obj}-fixed.json');hh,hrec=load_new(ROOT/'phase_results'/f'{a.seed}-{a.obj}-hard.json');assert base.digest(hh)==base.digest(m),(base.digest(hh),base.digest(m))
 mods={'frozen':frozen,'hard':m,'temporal_average':mean_models(snap),'independent_average':mean_models(reps),'phase_avg':phase_mean(mm),'phase_last':phase_mean(mm,(3,)),'phase_matrix':phase_mean(mm,kind='matrix'),'phase_vector':phase_mean(mm,kind='vector')}
 mods.update({f'leave{i}':phase_mean(mm,tuple(q for q in range(4) if q!=i)) for i in range(4)})
 ev={k:scores(v) for k,v in mods.items()};ev['phase_default']=scores(mm)
 out=dict(seed=a.seed,objective=a.obj,source_fork=rec['fork'],cts={'hard':c1,'independent':c2},eval=ev,weights={k:base.digest(v) for k,v in mods.items()},seconds=time.time()-t,torch=torch.__version__)
 p=Path(a.out);torch.save({k:v.state_dict() for k,v in mods.items()},p.with_suffix('.pt'));base.save_json(p,out)
 print('average',a.seed,a.obj,[(k,v['16-15-long']['correct']) for k,v in ev.items()],flush=True)

class Controller(nn.Module):
 def __init__(self,d,mode):
  super().__init__();self.mode=mode
  self.linear=nn.Linear(d,4) if mode=='dynamic' else None
  self.bias=nn.Parameter(torch.zeros(4)) if self.linear is None else None
  if self.linear is not None:nn.init.zeros_(self.linear.weight);nn.init.zeros_(self.linear.bias)
 def logits(self,q):return self.bias.expand(len(q),4) if self.linear is None else self.linear(F.layer_norm(q[:,0],(q.shape[-1],)))

def controlled(m,c,x,h,draws=None):
 with torch.no_grad():e=m.enc(x);q=e[:,:1];rows=e[:,1:]
 logps=[];choices=[];out=[]
 for t in range(h):
  if c.mode=='global' and t>0:act=choices[0]
  else:
   l=c.logits(q.detach());p=l.detach().softmax(-1).numpy();act=l.detach().argmax(-1).numpy() if draws is None else np.minimum((draws[t,:,None]>np.cumsum(p,1)).sum(1),3)
   logps.append(F.log_softmax(l,-1).gather(1,torch.from_numpy(act)[:,None]).squeeze(1))
  choices.append(act)
  with torch.no_grad():
   nq=torch.zeros_like(q)
   for b in range(4):
    ids=torch.from_numpy(np.flatnonzero(act==b))
    if len(ids):z=q[ids];rr=rows[ids];nq[ids]=m.blocks[b](z,torch.cat((z,rr),1))
   q=nq;out.append(m.out(m.final(q[:,0])))
 return torch.stack(out,1),torch.stack(logps,1).sum(1),np.stack(choices,0)

@torch.no_grad()
def eval_controller(m,c,x,y):
 h=y.shape[1];out=[];counts=np.zeros((h,4),int)
 for i in range(0,len(x),64):
  z,_,a=controlled(m,c,torch.from_numpy(x[i:i+64]),h);out.append(z.numpy())
  for t in range(h):counts[t]+=np.bincount(a[t],minlength=4)
 z=np.concatenate(out);ok=z.argmax(-1)==y;p=torch.from_numpy(z[:,-1]).softmax(-1).numpy();return dict(n=len(x),correct=int(ok[:,-1].sum()),all_steps=int(ok.all(1).sum()),traj=ok.sum(0).tolist(),expected=float(p[np.arange(len(x)),y[:,-1]].mean()),choices=counts.tolist(),bank_sha256=hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest())

def scheduler(a):
 t=time.time();source=Path(a.source);m,d=(r.load_final(source) if 'source_weights' in str(source) else load_new(source));assert isinstance(m,sb.Periodic)
 c=Controller(m.d,a.mode);opt=torch.optim.Adam(c.parameters(),lr=.003);dr=np.random.default_rng(54512+d['seed']);ar=np.random.default_rng(85301+d['seed']);cnt={'updates':600,'attempts':0,'wins':0,'mixed':0,'node_ticks':0,'attention_pair_ticks':0,'nonzero_updates':0};hh=hashlib.sha256();sh=hashlib.sha256();choices=np.zeros((4,4),int);before=base.digest(m)
 for i in range(600):
  h=int(dr.integers(1,5));x,f,s=base.tables(dr,24,8);y=base.target(f,s,h);hh.update(x.tobytes()+y.tobytes()+bytes([h]));x=np.repeat(x,8,0);y=np.repeat(y,8);u=ar.random((h,len(x)));sh.update(u.tobytes());z,logp,act=controlled(m,c,torch.from_numpy(x),h,u);wins=(z[:,-1].argmax(-1).numpy()==y).astype('f').reshape(24,8);adv=(wins-wins.mean(1,keepdims=True)).reshape(-1);loss=-(logp*torch.from_numpy(adv)).mean();opt.zero_grad();loss.backward();gn=nn.utils.clip_grad_norm_(c.parameters(),1.);opt.step();cnt['attempts']+=len(x);cnt['wins']+=int(wins.sum());cnt['mixed']+=int(((wins.sum(1)>0)&(wins.sum(1)<8)).sum());cnt['nonzero_updates']+=int(gn>1e-10);cnt['node_ticks']+=len(x)*h;cnt['attention_pair_ticks']+=len(x)*h*9
  for j in range(h):choices[j]+=np.bincount(act[j],minlength=4)
 assert base.digest(m)==before
 # Native selection is independent of the new OOD bank.
 schedules={f'single{i}':[i] for i in range(4)};nv={k:sum(r.score(m,*r.bank(8,h,'random',256,0),s)['correct'] for h in (1,2,3,4)) for k,s in schedules.items()};sel=max(nv,key=nv.get)
 E={k:eval_controller(m,c,x,y) for k,(x,y) in banks().items()};x,y,z,yy=r.cfbank();
 # Both terminal targets for same-multiset rewires; re-run batched controller to capture pair correctness.
 @torch.no_grad()
 def preds(x):return np.concatenate([controlled(m,c,torch.from_numpy(q),11)[0][:,-1].argmax(-1).numpy() for q in np.array_split(x,8)])
 pp=preds(x);qq=preds(z);E['counterfactual']=dict(n=len(y),both=int(((pp==y)&(qq==yy)).sum()),first=int((pp==y).sum()),second=int((qq==yy).sum()))
 out=dict(source=str(source),seed=d['seed'],source_objective=d['objective'],source_mode=d['mode'],mode=a.mode,backbone_hash=before,controller_params=sum(p.numel() for p in c.parameters()),counts=cnt,task_hash=hh.hexdigest(),action_hash=sh.hexdigest(),train_choices=choices.tolist(),native_select=sel,baseline={'default':scores(m),'selected':scores(m,schedules[sel]),'averaged':scores(r.averaged(m)),'random':scores(m,'random')},eval=E,controller={k:v.detach().tolist() for k,v in c.state_dict().items()},seconds=time.time()-t,torch=torch.__version__);base.save_json(Path(a.out),out)
 print('scheduler',source.name,a.mode,E['16-15-long']['correct'],flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('phase',choices=('average','scheduler'));p.add_argument('--seed',type=int);p.add_argument('--obj',choices=('ce','rl'));p.add_argument('--mode',choices=('global','dynamic'));p.add_argument('--source');p.add_argument('--out',required=True);a=p.parse_args();torch.set_num_threads(1);torch.set_num_interop_threads(1);(averaging if a.phase=='average' else scheduler)(a)
