import sys,os,json,copy,time,hashlib
from pathlib import Path
import torch
from torch import nn
SRC=Path('/scratch/memoozd/rrl/ut-published-composition-20261202')
sys.path.insert(0,str(SRC))
import run as baseline
torch.set_num_threads(48);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.manual_seed(4242)
mode=sys.argv[1];root=Path(os.environ['ORIGINAL']);out=Path(os.environ['OUTPUT']);out.mkdir(parents=True,exist_ok=True)
hist=json.loads((root/mode/'history.json').read_text());summary=json.loads((root/mode/'summary.json').read_text())
m,opt,v,cfg=baseline.load();m.eval();td=baseline.test_dataset(v)
i=613; hx,hy,hm,_,_=baseline.ebatch(td,[i]);assert int(hy[0])==119
def read():
 with torch.no_grad():
  z=baseline.logits_hook(m,32,hx,hm)
  return z.softmax(-1)[0,:,hy[0]].tolist(),z.argmax(-1)[0].tolist()
def state():return dict(m=copy.deepcopy(m.state_dict()),o=copy.deepcopy(opt.state_dict()))
def reset(st):
 m.load_state_dict(st['m']);opt.load_state_dict(copy.deepcopy(st['o']));opt.zero_grad(set_to_none=True)
def unpack(h):
 return [torch.tensor(h[k]) for k in ('x','y','mask','actions','adv')]
def obj(z,y,act,adv):
 if mode=='sampled':return -(z.log_softmax(-1).gather(-1,act)*adv).mean()
 return -z.softmax(-1)[torch.arange(len(y)),y].mean()
def native(x,mask,T):
 m.num_iterations=T;return m(x,mask).logits[:,-1,:]
prev,pred=read();trace=[dict(update=-1,p=prev,pred=pred)];best=-1;w=None;max_loss_error=0
for h in hist:
 x,y,mask,act,adv=unpack(h);old=state()
 opt.zero_grad(set_to_none=True);z=native(x,mask,h['T']);loss=obj(z,y,act,adv);max_loss_error=max(max_loss_error,abs(float(loss.detach())-h['loss']));loss.backward()
 torch.nn.utils.clip_grad_norm_(m.parameters(),float('inf'));opt.step()
 p,pred=read();trace.append(dict(update=h['i'],p=p,pred=pred))
 drop=prev[15]-p[15]
 if prev[15]>.5 and drop>best and drop>0:
  best=drop;w=dict(pre=old,post=state(),h=h,p0=prev,p1=p,drop=drop)
  torch.save(w,out/'loss_witness.pt')
 prev=p
 if h['i']%8==0:print(mode,h['i'],p[15],best,max_loss_error,flush=True)
end_hash=baseline.state_hash(m)
result=dict(mode=mode,trace=trace,max_loss_error=max_loss_error,end_hash=end_hash,expected_hash=summary['final_hash'],hash_match=end_hash==summary['final_hash'],witness=None)
(out/'trace.json').write_text(json.dumps(result,indent=2))
assert result['hash_match'] and max_loss_error<1e-7, 'replay not exact'
if w is None:sys.exit(0)
h=w['h'];x,y,mask,act,adv=unpack(h);T=h['T'];result['witness']={'i':h['i'],'T':T,'drop':best,'pre':w['p0'],'post':w['p1'],'step_counterfactuals':{}}
for name in ('full','zero','fresh_moments'):
 reset(w['pre'])
 if name=='zero':
  for p in m.parameters():p.grad=torch.zeros_like(p)
 else:
  loss=obj(native(x,mask,T),y,act,adv);loss.backward();torch.nn.utils.clip_grad_norm_(m.parameters(),float('inf'))
 if name=='fresh_moments':
  # same learning rate/betas/etc; remove optimizer history only
  opt.state.clear()
 opt.step();p,pred=read();result['witness']['step_counterfactuals'][name]=p
 if name=='full':result['witness']['full_replay_max_error']=max(float((val-w['post']['m'][k]).abs().max()) for k,val in m.state_dict().items())
reset(w['pre'])
# exact shared gradient dot product first, then occurrence-specific attribution.
train_loss=obj(native(x,mask,T),y,act,adv);pars=list(m.parameters());sg=torch.autograd.grad(train_loss,pars)
target=native(hx,hm,16)[0].log_softmax(-1)[hy[0]];tg=torch.autograd.grad(target,pars)
def dot(g,h):return sum(float(torch.dot(a.flatten(),b.flatten())) for a,b in zip(g,h) if a is not None and b is not None)
result['witness']['shared_projection']=-dot(sg,tg)
# Use distinct identical copies per occurrence; noncore shared. 16 virtual passes.
blocks=nn.ModuleList([copy.deepcopy(m.blocks) for _ in range(16)])
groups=[list(b.parameters()) for b in blocks];flat=[p for g in groups for p in g];N=len(groups[0]);nc=[p for n,p in m.named_parameters() if not n.startswith('blocks.')];P=len(flat)
def forward(x,mask,L):
 h=m.dropout(m.token_embedding(x));am=(1-mask[:,None,None,:].to(h.dtype))*-10000.
 for c in blocks[:L]:
  for b in c:h=b(h,attention_mask=am)[0]
 return m.lm_head(m.ln_f(h))[:,-1,:]
vtrain=forward(x,mask,T);vtarget=forward(hx,hm,16)
s=torch.autograd.grad(obj(vtrain,y,act,adv),flat+nc,allow_unused=True)
g=torch.autograd.grad(vtarget[0].log_softmax(-1)[hy[0]],flat+nc,allow_unused=True)
mat=[[-dot(s[a*N:(a+1)*N],g[b*N:(b+1)*N]) for b in range(16)] for a in range(T)]
noncore=-dot(s[P:],g[P:]);combined=sum(map(sum,mat))+noncore
result['witness'].update(matrix=mat,diagonal=sum(mat[a][a] for a in range(T)),noncore=noncore,combined=combined,projection_difference=combined-result['witness']['shared_projection'])
(out/'trace.json').write_text(json.dumps(result,indent=2));print('complete',mode,result['witness']['i'],best,result['witness']['shared_projection'],combined,flush=True)
