import argparse,json,time,os,hashlib,math
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

class Core(nn.Module):
 def __init__(self,d=24):
  super().__init__();self.emb=nn.Linear(3,d);self.update=nn.Sequential(nn.Linear(d*10,2*d),nn.SiLU(),nn.Linear(2*d,d));self.norm=nn.LayerNorm(d);self.out=nn.Linear(d,1)
 def forward(self,board,br,bc,steps,trace=False):
  b,n,_=board.shape;vals=torch.arange(1,n+1,device=board.device).view(1,1,1,n)
  v=board.unsqueeze(-1);known=(v>0).expand(-1,-1,-1,n)
  x=torch.stack([(v==vals),known&(v!=vals),~known],dim=-1).float()
  e=self.emb(x);h=e;res=[]
  for _ in range(steps):
   def reduce(z,axes):
    return [z.mean(dim=axes,keepdim=True),z.amax(dim=axes,keepdim=True)]
   means=reduce(h,2)+reduce(h,1)+reduce(h,3)
   blocks=h.reshape(b,n//br,br,n//bc,bc,n,-1)
   means.extend([z.expand_as(blocks).reshape_as(h) for z in reduce(blocks,(2,4))])
   z=torch.cat([h,e]+[p.expand_as(h) for p in means],dim=-1)
   h=self.norm(h+self.update(z))
   if trace:res.append(self.out(h).squeeze(-1))
  return res if trace else self.out(h).squeeze(-1)

def valid(grid,br,bc):
 # Last two dimensions are board; all earlier axes independent proposals.
 n=grid.shape[-1];target=torch.arange(1,n+1,device=grid.device)
 rows=(grid.sort(-1).values==target).all(-1).all(-1)
 cols=(grid.transpose(-1,-2).sort(-1).values==target).all(-1).all(-1)
 lead=grid.shape[:-2];r=len(lead)
 blocks=grid.reshape(*lead,n//br,br,n//bc,bc).transpose(r+1,r+2).reshape(*lead,n,n)
 boxes=(blocks.sort(-1).values==target).all(-1).all(-1)
 return rows&cols&boxes

def sample(logits,clues,G,gen):
 b,n,_,_=logits.shape;flat=logits.log_softmax(-1).reshape(b,n*n,n)
 # Each blank's value is independently sampled from native model scores,
 # including conflicting choices. Givens are not output decisions.
 vals=torch.multinomial(flat.detach().exp().flatten(0,1),G,replacement=True,generator=gen).reshape(b,n*n,G).transpose(1,2)
 lp=flat.gather(-1,vals.transpose(1,2)).transpose(1,2)
 mask=clues.reshape(b,n*n).eq(0)
 score=(lp*mask[:,None,:]).sum(-1)
 grids=torch.where(clues.view(b,1,n,n)>0,clues.view(b,1,n,n),vals.reshape(b,G,n,n)+1)
 return grids,score

def greedy(logits,board):
 return torch.where(board>0,board,logits.argmax(-1)+1)

def get_bank(pan,device):
 n=pan['n'];return torch.tensor(pan['boards'],device=device,dtype=torch.long).reshape(-1,n,n)

def evaluate(model,doc,device):
 result={}
 with torch.no_grad():
  for key,panel in doc['data'].items():
   if key.startswith('train'):continue
   board=get_bank(panel,device);n,br,bc=panel['n'],panel['br'],panel['bc'];records=[]
   for s in range(0,len(board),4 if n==9 else 16):
    b=board[s:s+(4 if n==9 else 16)]
    seq=model(b,br,bc,32,trace=True)
    traces=[]
    for tick,l in enumerate(seq,1):
     g=greedy(l,b);a=valid(g,br,bc)
     # Keep every precise greedy output to diagnose lost validity/constraint failure.
     traces.append(dict(tick=tick,grid=g.cpu().flatten(1).tolist(),valid=a.cpu().tolist()))
    records.append(traces)
   result[key]=records
 return result

def main():
 p=argparse.ArgumentParser();p.add_argument('--banks',required=True);p.add_argument('--out',required=True);p.add_argument('--device',default='cuda');p.add_argument('--steps',type=int,default=1200);args=p.parse_args()
 device=args.device;torch.manual_seed(84041);torch.set_float32_matmul_precision("highest");torch.set_num_threads(2);st=time.monotonic()
 raw=Path(args.banks).read_bytes();doc=json.loads(raw);out=Path(args.out)
 common=Core();initial={k:v.clone() for k,v in common.state_dict().items()};params=sum(x.numel() for x in common.parameters())
 result=dict(metadata=dict(seed=84041,job=os.environ.get('SLURM_JOB_ID'),device=torch.cuda.get_device_name() if device=='cuda' else 'CPU',torch=torch.__version__,
   bank_sha256=hashlib.sha256(raw).hexdigest(),parameters=params,steps=args.steps,group=64,batch=48,loops=4),arms={})
 target=get_bank(doc['data']['train_target'],device);broad=get_bank(doc['data']['train_broad'],device)
 # Exact verifier independent unit checks against classical validity for positive and negative example.
 from data import solve,valid as scalar_valid
 for n,br,bc in ((4,2,2),(6,2,3),(9,3,3)):
  pp=next(v for k,v in doc['data'].items() if v['n']==n and not k.startswith('train'));gg=pp['boards'][0];ss,_=solve(gg,n,br,bc,1);s=ss[0];bad=s.copy();bad[0]=bad[1]
  for g in (s,bad):assert bool(valid(torch.tensor(g,device=device).reshape(1,n,n),br,bc).item())==scalar_valid(g,gg,n,br,bc)
 for arm in ('ordinary','expose_then_native'):
  model=Core().to(device);model.load_state_dict(initial);opt=torch.optim.Adam(model.parameters(),lr=.001)
  rng=np.random.default_rng(84042);gen=torch.Generator(device=device).manual_seed(84043)
  B,G=48,64;history=[];tape=np.empty((args.steps,B,G,16),dtype=np.uint8);roots=np.empty((args.steps,B),dtype=np.int32);root_is_broad=np.zeros((args.steps,B),dtype=np.bool_);rwd=np.empty((args.steps,B,G),dtype=np.bool_);native_logits=np.empty((args.steps,B,4,4,4),dtype=np.float32)
  for t in range(args.steps):
   ix=rng.integers(0,len(target),size=B);jx=rng.integers(0,len(broad),size=B)
   x=target[torch.tensor(ix,device=device)];roots[t]=ix
   if arm=='expose_then_native' and t<args.steps//2:
    x=x.clone();x[B//2:]=broad[torch.tensor(jx[B//2:],device=device)];root_is_broad[t,B//2:]=True;roots[t,B//2:]=jx[B//2:]
   logits=model(x,2,2,4);grids,score=sample(logits,x,G,gen);reward=valid(grids,2,2).float()
   adv=(reward-reward.mean(-1,keepdim=True))/(reward.std(-1,unbiased=False,keepdim=True)+1e-6)
   loss=-(score*adv).mean();opt.zero_grad(set_to_none=True)
   mixed=int((reward.std(-1)>0).sum())
   if mixed:
    loss.backward();gn=float(nn.utils.clip_grad_norm_(model.parameters(),5));opt.step()
   else:gn=0.0
   with torch.no_grad():g=valid(greedy(logits,x),2,2);ok=int(g.sum())
   history.append(dict(t=t,success=int(reward.sum()),mixed=mixed,greedy=ok,loss=float(loss),gradnorm=gn,mean_blanks=float(x.eq(0).sum()/B)))
   tape[t]=grids.detach().cpu().reshape(B,G,16).numpy();rwd[t]=reward.detach().cpu().bool().numpy();native_logits[t]=logits.detach().cpu().numpy()
   if t%100==0:print(arm,t,history[-1],flush=True)
  # Full trace on all evaluation roots at all loops. Save complete sampled training archive separately.
  ev=evaluate(model,doc,device)
  armrec=dict(history=history,eval=ev,seconds=time.monotonic()-st)
  result['arms'][arm]=armrec
  np.savez_compressed(out.parent/f'{arm}_tape.npz',grids=tape,givens_index=roots,broad=root_is_broad,rewards=rwd,logits=native_logits)
  torch.save({'initial':initial,'final':model.state_dict()},out.parent/f'{arm}_weights.pt')
  out.write_text(json.dumps(result,separators=(',',':'))+'\n')
  print('completed',arm,flush=True)
 result['metadata']['seconds']=time.monotonic()-st
 if device=='cuda':result['metadata']['peak_cuda_bytes']=torch.cuda.max_memory_allocated()
 out.write_text(json.dumps(result,separators=(',',':'))+'\n')
if __name__=='__main__':main()
