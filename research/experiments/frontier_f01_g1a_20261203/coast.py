import sys,os,json,copy,time,math
from pathlib import Path
import torch
SRC=Path('/scratch/memoozd/rrl/ut-published-composition-20261202');sys.path.insert(0,str(SRC))
import run as baseline
torch.set_num_threads(48);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.manual_seed(4242)
torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
pre=int(sys.argv[1]);out=Path(f'pre{pre}.jsonl')
assert not out.exists()
m,opt,v,cfg=baseline.load();m.eval()
with torch.serialization.safe_globals([torch.torch_version.TorchVersion]):
 st=torch.load(f'pre{pre}.pt',map_location='cpu',weights_only=True)
td=baseline.test_dataset(v);seen={};ids=[]
for i,r in enumerate(td.data):
 h=int(r['type'].split('hop')[0]);seen[h]=seen.get(h,0)+1
 if h in (*range(2,9),*range(13,20)) and seen[h]<=20:ids.append(i)
batches=[];targets=[];hops=[]
for k in range(0,len(ids),64):
 x,y,mask,_,ty=baseline.ebatch(td,ids[k:k+64]);batches.append((x,y,mask));targets.extend(y.tolist());hops.extend(int(t.split('hop')[0]) for t in ty)
# Confirm sampled training tensors not literally identical to selected evaluation prompts.
hist=json.loads(Path('/scratch/memoozd/rrl/kohli-terminal-audit-20261203/sampled/history.json').read_text())
train={tuple(a) for h in hist for a in h['x']}
assert not any(tuple(a) in train for x,y,mask in batches for a in x.tolist())
p=list(m.parameters())
def restore():
 m.load_state_dict(st['m']);opt.load_state_dict(copy.deepcopy(st['o']));opt.zero_grad(set_to_none=True)
restore();orig=[x.detach().clone() for x in p]
def norm(xs):return math.sqrt(sum(float(x.double().square().sum()) for x in xs))
n0=norm(orig);t0=time.monotonic()
def delta():return [x.detach()-o for x,o in zip(p,orig)]
@torch.no_grad()
def apply(ds):
 for x,o,d in zip(p,orig,ds):x.copy_(o+d)
@torch.no_grad()
def eval_save(name,horizon,d,extra=None):
 preds=[];margins=[]
 for x,y,mask in batches:
  z=baseline.logits_hook(m,16,x,mask);pr=z.argmax(-1)
  trg=z.gather(-1,y[:,None,None].expand(-1,16,1)).squeeze(-1)
  others=z.scatter(-1,y[:,None,None].expand(-1,16,1),float('-inf')).amax(-1)
  preds.extend(pr.tolist());margins.extend((trg-others).tolist())
 row=dict(pre=pre,arm=name,horizon=horizon,relative_l2=norm(d)/n0,tensor_l2=[float(x.norm()) for x in d],preds=preds,margins=margins,targets=targets,hops=hops,ids=ids,seconds=time.monotonic()-t0,extra=extra)
 with out.open('a') as f:f.write(json.dumps(row)+'\n')
 short=[a[-1]==b for a,b,h in zip(preds,targets,hops) if h<=8];long=[a[-1]==b for a,b,h in zip(preds,targets,hops) if h>=13]
 print(pre,name,horizon,sum(short),len(short),sum(long),len(long),round(row['seconds'],1),flush=True)
def coast(name,horizons):
 restore()
 if name in ('momentum','no_m_no_wd'):
  for g in opt.param_groups:g['weight_decay']=0.
 if name in ('decay','no_m_no_wd'):
  for x in p:opt.state[x]['exp_avg'].zero_()
 saved={}
 for i in range(1,max(horizons)+1):
  for x in p:x.grad=None if name=='grad_none' else torch.zeros_like(x)
  opt.step()
  if i in horizons:
   d=delta()
   if name in ('no_m_no_wd','grad_none'):assert norm(d)==0.
   eval_save(name,i,d)
   if name=='actual':saved[i]=(d, [opt.state[x]['exp_avg_sq'].detach().clone() for x in p])
 return saved
eval_save('frozen',0,delta(),dict(parameter_dtype=str(p[0].dtype),groups=[{k:v for k,v in g.items() if k!='params'} for g in opt.param_groups],parameter_shapes=[list(x.shape) for x in p]))
actual=coast('actual',[1,5,10,20])
coast('momentum',[1,5,10,20]);coast('decay',[1,5,10,20]);coast('no_m_no_wd',[20]);coast('grad_none',[20])
for h,(d,vs) in actual.items():
 apply([-a for a in d]);eval_save('opposite',h,delta())
 if h not in (5,20):continue
 for j in range(4):
  rng=torch.Generator().manual_seed(5913+1000*pre+100*h+j)
  for fam in ('global','tensor','preconditioner'):
   rr=[]
   for a,var in zip(d,vs):
    if fam=='preconditioner':
     scale=var.sqrt().add_(1e-8); b=(a*scale).flatten()[torch.randperm(a.numel(),generator=rng)].reshape(a.shape)/scale
    else:b=torch.randn(a.shape,generator=rng)
    if fam!='global':b.mul_(a.norm()/b.norm().clamp_min(1e-30))
    rr.append(b)
   if fam=='global':
    fact=norm(d)/norm(rr)
    rr=[b*fact for b in rr]
   apply(rr);eval_save(f'{fam}_{j}',h,delta())
print('DONE',pre,flush=True)
