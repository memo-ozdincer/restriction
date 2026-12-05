"""Frozen TRM + matched-capacity learned edit transport. Final child labels only."""
import argparse,ast,dataclasses,json,time,math,random,collections,os
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
from torch import nn
from safetensors.torch import load_file
from data import valid
def main():
 p=argparse.ArgumentParser();p.add_argument('--model',required=True);p.add_argument('--out',required=True);p.add_argument('--updates',type=int,default=400);p.add_argument('--batch',type=int,default=16);a=p.parse_args()
 torch.manual_seed(604532);torch.set_num_threads(4);st=time.monotonic()
 src=Path(a.model);tree=ast.parse((src/'trm.py').read_text());allow={'Config','trunc_normal_','rms_norm','rotary','Linear','SwiGLU','Attention','Block','TRM'};defs=[node for node in tree.body if isinstance(node,(ast.ClassDef,ast.FunctionDef)) and node.name in allow];assert len(defs)==len(allow)
 env=dict(torch=torch,nn=nn,F=F,math=math,dataclass=dataclasses.dataclass,SEQ_LEN=81,VOCAB=11,FRONT=16,EXPANSION=4);exec(compile(ast.Module(body=defs,type_ignores=[]),str(src/'trm.py'),'exec'),env)
 cfg=env['Config'](**json.loads((src/'config.json').read_text()));m=env['TRM'](cfg,torch.bfloat16);m.load_state_dict(load_file(src/'model.safetensors'));m.cuda().eval();m.requires_grad_(False)
 assert cfg.hidden_size==512;rope=None if cfg.mlp_t else (m.rope_cos,m.rope_sin);work=collections.Counter()
 def step(y,z,x):
  for _ in range(cfg.h_cycles):y,z=m.recurse(x,y,z,rope)
  return y,z,m.lm_head(y)[:,16:],m.q_head(y[:,0]).float()[:,0]
 def emb(p):return m.embed(torch.as_tensor(p,device='cuda')+1)
 class Adapter(nn.Module):
  def __init__(self):
   super().__init__();D=cfg.hidden_size;self.fc=nn.Linear(8*D,128);self.out=nn.Linear(128,2+2*D);nn.init.zeros_(self.out.weight);nn.init.zeros_(self.out.bias)
   with torch.no_grad():self.out.bias[:2].fill_(-2.)
  def forward(self,sy,sz,xc,dx,y0,z0):
   f=[v.float()/(v.float().square().mean(-1,keepdim=True)+1e-6).sqrt() for v in (sy,sz,xc,dx)]
   h=torch.cat(f,-1);glob=h.mean(1,keepdim=True).expand_as(h);o=self.out(F.silu(self.fc(torch.cat([h,glob],-1))))
   gate=o[...,:2].sigmoid();dy,dz=o[...,2:].chunk(2,dim=-1)
   y=(y0.float()+gate[...,0:1]*(sy.float()-y0.float())+.1*dy).to(y0.dtype)
   z=(z0.float()+gate[...,1:2]*(sz.float()-z0.float())+.1*dz).to(z0.dtype)
   return y,z,gate
 def prepare(path,name):
  rows=json.loads(Path(path).read_text())['rows'];cache=collections.defaultdict(list);parents=[]
  with torch.no_grad():
   for off in range(0,len(rows),16):
    batch=rows[off:off+16];ps=[]
    for r in batch:
     p=r['original'].copy();p[r['edit_index']]=0;assert p==[0 if j==r['edit_index'] else x for j,x in enumerate(r['edited'])];ps.append(p)
    child=[v for r in batch for v in (r['original'],r['edited'])];targets=[v for r in batch for v in (r['original_solution'],r['edited_solution'])]
    yp,zp=m.initial(len(ps));xp=emb(ps)
    # Parent state uses no labels or child clue.
    for _ in range(2):yp,zp,l,q=step(yp,zp,xp)
    work[name+'_parent']+=len(ps)*2
    pred=l.argmax(-1);parents.extend((pred-1).cpu().tolist())
    dp=m.embed(pred).repeat_interleave(2,0);xc=emb(child);dx=xc-xp.repeat_interleave(2,0);y0,z0=m.initial(len(child))
    for key,val in [('y',yp.repeat_interleave(2,0)),('z',zp.repeat_interleave(2,0)),('decoded',dp),('x',xc),('dx',dx),('y0',y0.clone()),('z0',z0.clone()),('gt',torch.tensor(targets,device='cuda')+1),('clues',torch.tensor(child,device='cuda'))]:cache[key].append(val)
  cache={k:torch.cat(v) for k,v in cache.items()}
  return cache,rows,parents
 train,trainrows,_=prepare('train_pairs.json','train');val,valrows,valpar=prepare('validation_pairs.json','val');test,testrows,testpar=prepare('test_pairs.json','test')
 def source(d,kind,i):
  if kind=='true':return d['y'][i],d['z'][i]
  if kind=='decoded':return d['decoded'][i],d['decoded'][i]
  if kind=='cold':return d['y0'][i],d['z0'][i]
  # misaligned source control only, one parent rotation with corresponding branch.
  j=(i+2)%len(d['x'])
  if kind=='shuffled_z':return d['y'][i],d['z'][j]
  if kind=='shuffled_both':return d['y'][j],d['z'][j]
  raise ValueError(kind)
 out={'config':{'checkpoint':'jgalego/trm-sudoku-extreme@30156fa12589440ab3c89ac2de1472e49335a8aa','seed':604532,'train_updates':a.updates,'batch':a.batch,'lr':0.0005,'supervision':'final child label CE only','parent_steps':2,'device':torch.cuda.get_device_name(),'torch':torch.__version__},'training':{},'validation':{},'test':{}}
 def save():
  out['wall']=time.monotonic()-st;out['work_supervision_ticks']=dict(work);out['peak_gpu']=torch.cuda.max_memory_allocated();Path(a.out).write_text(json.dumps(out,separators=(',',':'))+'\n')
 rng=np.random.default_rng(604533);N=len(train['x']);schedule=[]
 while len(schedule)<a.updates:
  order=rng.permutation(N)
  schedule += [torch.tensor(order[i:i+a.batch],device='cuda') for i in range(0,N-a.batch+1,a.batch)]
 schedule=schedule[:a.updates]
 modeldir=Path('adapter_weights');modeldir.mkdir(exist_ok=False)
 def fit(kind):
  torch.manual_seed(604534);model=Adapter().cuda();opt=torch.optim.AdamW(model.parameters(),lr=.0005,weight_decay=.01);out['adapter_params']=sum(p.numel() for p in model.parameters());history=[]
  model.train()
  for t,i in enumerate(schedule):
   sy,sz=source(train,kind,i);y,z,gate=model(sy,sz,train['x'][i],train['dx'][i],train['y0'][i],train['z0'][i]);y,z,log,q=step(y,z,train['x'][i])
   loss=F.cross_entropy(log.float().reshape(-1,11),train['gt'][i].reshape(-1));opt.zero_grad(set_to_none=True);loss.backward();gn=torch.nn.utils.clip_grad_norm_(model.parameters(),1.);opt.step();work[kind+'_train_forward_backward']+=len(i)
   if t==0 or (t+1)%20==0:
    rr={'step':t+1,'loss':float(loss.detach()),'norm':float(gn),'exact':int((log.argmax(-1)==train['gt'][i]).all(1).sum()),'gate_mean':gate.detach().mean((0,1)).cpu().tolist()}
    history.append(rr);print(kind,rr,flush=True)
  out['training'][kind]=history;torch.save(model.state_dict(),modeldir/f'{kind}.pt');model.eval();return model
 def evaluate(model,kind,d,rows,parent,name):
  allrec=[]
  with torch.no_grad():
   for off in range(0,len(d['x']),32):
    i=torch.arange(off,min(off+32,len(d['x'])),device='cuda')
    if model is None:
     y,z=d['y0'][i],d['z0'][i];gate=None
    else:
     sy,sz=source(d,kind,i);y,z,gate=model(sy,sz,d['x'][i],d['dx'][i],d['y0'][i],d['z0'][i])
    rec={'offset':off,'gate':None if gate is None else gate.float().mean(1).cpu().tolist(),'ticks':[]}
    # Same parent decoded autoaccept in every parent-aware method is computed downstream.
    for t in range(1,17):
     y,z,l,q=step(y,z,d['x'][i]);work[name+'_'+kind]+=len(i)
     pred=(l.argmax(-1)-1).cpu().tolist();cl=d['clues'][i].cpu().tolist()
     rec['ticks'].append({'valid':[valid(g,p,9,3,3) for g,p in zip(pred,cl)],'grid':pred,'q':q.cpu().tolist()})
    allrec.append(rec)
  return allrec
 out['validation']['parents']=valpar;out['test']['parents']=testpar
 # All baseline/learned models use same fixed 400 updates, no checkpoint selection.
 for kind in ('true','decoded','cold'):
  model=fit(kind);out['validation'][kind]=evaluate(model,kind,val,valrows,valpar,'validation');out['test'][kind]=evaluate(model,kind,test,testrows,testpar,'test')
  if kind=='true':
   for shuf in ('shuffled_z','shuffled_both'):out['test'][shuf]=evaluate(model,shuf,test,testrows,testpar,'test')
  save();del model
 out['test']['native_cold']=evaluate(None,'native_cold',test,testrows,testpar,'test');save()
 assert not any(p.grad is not None for p in m.parameters())
if __name__=='__main__':main()
