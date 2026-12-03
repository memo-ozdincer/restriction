import os
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
import argparse,hashlib,itertools,json,time,gzip,random
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
C=32;D=32;HEADS=4;H=4;B=64;G=8;SEED=43;IN=4*C+4+2
P=Path(__file__).resolve().parent

def chain(bits):
 v=1-bits[:,0]*bits[:,1]
 for t in range(2,bits.shape[1]):v=1-v*bits[:,t]
 return v

def conditions(rng,n,b):
 ids=rng.random((b,C)).argsort(1)[:,:n];order=rng.random((b,n)).argsort(1);swap=rng.integers(0,2,size=b)
 return ids,order,swap

def make(ids,order,swap,bits,shallow,deep):
 # deep=1 chooses chain, deep=0 chooses shallow; actual selector flips if branch order swapped.
 b,n=ids.shape; m=bits.shape[1]; assert n==2*m+2
 z=np.zeros((b,n,IN),np.float32);I=np.arange(b);j=np.arange(n)
 z[I[:,None],j,ids]=1
 z[:,:m+2,4*C]=1
 literals=np.column_stack((deep^swap,shallow,bits));z[I[:,None],np.arange(m+2),4*C+4+literals]=1
 for k in range(m-1):
  t=m+2+k;a=2 if k==0 else t-1;c=3+k;z[:,t,4*C+1]=1;z[I,t,C+ids[:,a]]=1;z[I,t,2*C+ids[:,c]]=1
 z[:,-1,4*C+2]=1;z[I,n-1,C+ids[:,0]]=1
 # select true operand A unless swap=1; true is deep if swap0.
 z[I,n-1,2*C+ids[np.arange(b),np.where(swap==0,n-2,1)]]=1
 z[I,n-1,3*C+ids[np.arange(b),np.where(swap==0,1,n-2)]]=1
 z=z[I[:,None],order];q=np.zeros((b,1,IN),np.float32);q[I,0,ids[:,-1]]=1;q[:,:,4*C+3]=1
 return np.concatenate((q,z),1),np.where(deep,chain(bits),shallow).astype(np.int64)

def random_bank(rng,b,m=4):
 n=2*m+2;ids,order,swap=conditions(rng,n,b);allbits=np.array(list(itertools.product((0,1),repeat=m)));val=chain(allbits);target=rng.integers(0,2,size=b);bits=np.empty((b,m),int)
 for y in (0,1):sel=target==y;bits[sel]=allbits[rng.choice(np.flatnonzero(val==y),sel.sum())]
 shallow=rng.integers(0,2,size=b);deep=rng.integers(0,2,size=b);x,y=make(ids,order,swap,bits,shallow,deep)
 return x,y,deep

def oracle(x):
 out=[]
 for rows in x:
  d={int(z[:C].argmax()):z for z in rows[1:]};root=int(rows[0,:C].argmax());memo={};seen=set()
  def ev(i):
   if i in memo:return memo[i]
   assert i not in seen and i in d;seen.add(i);r=d[i];op=int(r[4*C:4*C+4].argmax());args=[int(r[k*C:(k+1)*C].argmax()) for k in (1,2,3)]
   if op==0:v=int(r[-2:].argmax())
   elif op==1:v=1-ev(args[0])*ev(args[1])
   elif op==2:v=ev(args[1] if ev(args[0]) else args[2])
   else:raise ValueError(op)
   seen.remove(i);memo[i]=v;return v
  out.append(ev(root))
 return np.array(out)

class Block(nn.Module):
 def __init__(self):
  super().__init__();self.n1=nn.LayerNorm(D);self.qkv=nn.Linear(D,3*D);self.o=nn.Linear(D,D);self.n2=nn.LayerNorm(D);self.ff=nn.Sequential(nn.Linear(D,2*D),nn.GELU(),nn.Linear(2*D,D))
 def forward(self,x):
  b,n,d=x.shape;q,k,v=self.qkv(self.n1(x)).reshape(b,n,3,HEADS,D//HEADS).permute(2,0,3,1,4).unbind(0);a=F.scaled_dot_product_attention(q,k,v).transpose(1,2).reshape(b,n,D);h=x+self.o(a);return h+self.ff(self.n2(h))
class Model(nn.Module):
 def __init__(self):
  super().__init__();self.enc=nn.Linear(IN,D);self.block=Block();self.norm=nn.LayerNorm(D);self.out=nn.Linear(D,2)
 def forward(self,x,h=H,trace=False):
  e=self.enc(x);z=e;outs=[]
  for _ in range(h):
   z=self.block(torch.cat((z[:,:1],z[:,1:]+e[:,1:]),1));outs.append(self.out(self.norm(z[:,0])))
  return torch.stack(outs,1) if trace else outs[-1]

def digest(m):return hashlib.sha256(b''.join(p.detach().numpy().tobytes() for p in m.parameters())).hexdigest()
@torch.no_grad()
def eval_bank(m,bank):
 x,y,deep=bank;a=torch.cat([m(torch.tensor(z)) for z in np.array_split(x,8)]);p=a.softmax(-1).numpy();correct=p.argmax(1)==y
 return dict(n=len(y),score=float(correct.mean()),probc=float(p[np.arange(len(y)),y].mean()),shallow=float(correct[deep==0].mean()),deep=float(correct[deep==1].mean()),majority=float(max(y.mean(),1-y.mean())))

@torch.no_grad()
def diagnostic(model,m,contexts,h,seed):
 rng=np.random.default_rng(seed);n=2*m+2;ids,order,swap=conditions(rng,n,contexts);bits=np.array(list(itertools.product((0,1),repeat=m)));v=len(bits);X=[];Y=[]
 # axis: context, shallow value, activation selector (deep=1), complete deep assignment
 for c in range(contexts):
  bit=np.tile(bits,(4,1));sh=np.repeat([0,0,1,1],v);dep=np.repeat([0,1,0,1],v);x,y=make(np.repeat(ids[c:c+1],4*v,0),np.repeat(order[c:c+1],4*v,0),np.repeat(swap[c:c+1],4*v),bit,sh,dep);assert np.array_equal(oracle(x),y);X.append(x);Y.append(y)
 X=np.concatenate(X);Y=np.concatenate(Y).reshape(contexts,2,2,v);lg=torch.cat([model(torch.tensor(X[i:i+64]),h,True) for i in range(0,len(X),64)]).numpy().reshape(contexts,2,2,v,h,2);pred=lg.argmax(-1);ok=pred==Y[...,None]
 durable=np.logical_and.accumulate(ok[...,::-1],axis=-1)[...,::-1]
 shallow=durable[:,:,0].all(axis=2);deep=durable[:,:,1].all(axis=(1,2));shallow_both=shallow.all(1);qualified=shallow_both[:,-1]&deep[:,-1]
 opp=Y[:,:,0]!=Y[:,:,1];pair=(durable[:,:,0]&durable[:,:,1]);pair_counts=(pair&opp[...,None]).sum(axis=(0,1,2));opp_count=int(opp.sum())
 out=dict(bits=m,contexts=contexts,h=h,n=int(len(X)),score_by_tick=ok.mean(axis=(0,1,3)).tolist(),durable_by_tick=durable.mean(axis=(0,1,3)).tolist(),shallow_all_variants_per_shallow_tick=shallow.sum(axis=(0,1)).tolist(),shallow_both_values_tick=shallow_both.sum(axis=0).tolist(),deep_all_values_variants_tick=deep.sum(axis=0).tolist(),opposite_pairs=opp_count,opposite_durable_both_tick=pair_counts.tolist(),both_qualified=int(qualified.sum()),qualified_shallow_tick=shallow_both[qualified].sum(0).tolist(),qualified_deep_tick=deep[qualified].sum(0).tolist())
 raw=dict(bits=m,contexts=contexts,h=h,ids=ids.tolist(),order=order.tolist(),swap=swap.tolist(),bitstrings=bits.tolist(),truth=Y.tolist(),logits=lg.tolist(),pred=pred.tolist());return out,raw

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--mode',choices=['rl','ce'],required=True);args=ap.parse_args();t=time.monotonic();torch.set_num_threads(1);torch.manual_seed(SEED);rng=np.random.default_rng(SEED);act=torch.Generator().manual_seed(SEED+1);model=Model();opt=torch.optim.Adam(model.parameters(),lr=.001);initial=digest(model);bank=random_bank(np.random.default_rng(57201),512);assert np.array_equal(oracle(bank[0]),bank[1]);history=[dict(step=0,**eval_bank(model,bank))];samples=0;mixed=0;positive=0;stop_reason='fixed_endpoint';updates=0
 # permutation invariant sanity check, independent exact oracle for random training sample
 x,y,_=random_bank(np.random.default_rng(5280),64); assert np.array_equal(oracle(x),y);xx=x.copy();xx[:,1:]=xx[:,1:][:,::-1];assert np.array_equal(oracle(xx),y);err=(model(torch.tensor(x))-model(torch.tensor(xx))).abs().max().item();assert err<1e-4
 for step in range(1,1801):
  x,y,_=random_bank(rng,B);tx=torch.tensor(x);ty=torch.tensor(y);z=model(tx);logp=z.log_softmax(-1)
  if args.mode=='ce':loss=F.cross_entropy(z,ty);samples+=B
  else:
   probs=logp.detach().exp()[:,1:];a=(torch.rand(B,G,generator=act)<probs).long();reward=(a==ty[:,None]).float();adv=(reward-reward.mean(1,keepdim=True))/(reward.std(1,keepdim=True,unbiased=False)+1e-6);loss=-(logp.gather(1,a)*adv).mean();samples+=B*G;positive+=int(reward.sum());mixed+=int((reward.max(1).values!=reward.min(1).values).sum())
  opt.zero_grad();loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1);opt.step();updates+=1
  if step in (100,250,500,1000,1500,1800):
   d=dict(step=step,**eval_bank(model,bank));history.append(d);print(args.mode,d,time.monotonic()-t,flush=True)
   if step==250 and d['score']<=.56 and d['probc']<=.53:stop_reason='native_smoke_failed';break
 panel=[];raw=[]
 for m,n in ((4,32),(6,16)):
  for h in (4,8):
   d,r=diagnostic(model,m,n,h,13801+m);panel.append(d);raw.append(r);print(args.mode,'panel',d,flush=True)
 out=dict(mode=args.mode,seed=SEED,init_sha=initial,final_sha=digest(model),parameters=sum(p.numel() for p in model.parameters()),updates=updates,samples=samples,positive_rl=positive,mixed_groups_rl=mixed,stop_reason=stop_reason,history=history,panels=panel,permutation_max_logit_error=err,elapsed=time.monotonic()-t,torch=torch.__version__,numpy=np.__version__,script_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
 (P/f'{args.mode}_results.json').write_text(json.dumps(out,indent=2));torch.save(model.state_dict(),P/f'{args.mode}.pt')
 with gzip.GzipFile(P/f'{args.mode}_raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(raw,separators=(',',':')).encode())
if __name__=='__main__':main()
