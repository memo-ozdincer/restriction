import sys,time,json,math,argparse
from pathlib import Path
import numpy as np,torch
import run
from model_source import Model,HEADS,sh,xbits
from torch.nn import functional as F
p=argparse.ArgumentParser();p.add_argument('--checkpoint',required=True);p.add_argument('--out',type=Path,required=True);q=p.parse_args();OUT=q.out;OUT.mkdir(parents=True,exist_ok=True)
torch.set_num_threads(2)
m=Model('static-key');ck=torch.load(q.checkpoint,weights_only=True,map_location='cpu');m.load_state_dict(ck['model']);m.eval();assert sh(m)==ck.get('model_hash',ck.get('hash'))
def compose_trace(h,nxt):
 b,n,d=h.shape;block=m.block;a=block.n1(h);ks=block.nk(m.key(nxt[...,:10]));v=block.n1(m.e(nxt))
 def s(x):return x.reshape(b,n,HEADS,d//HEADS).transpose(1,2)
 q,k,va=s(block.q(a)),s(block.k(ks)),s(block.v(v));scores=q@k.transpose(2,3)/math.sqrt(d//HEADS)
 out=F.scaled_dot_product_attention(q,k,va).transpose(1,2).reshape(b,n,d)
 hh=h+block.o(out);return hh+block.ff(block.n2(hh)),scores[:,3]
def generate(n,L,near=False):
 ids,f,y,x=run.gen(1021248+n*100+L,64,n,L)
 if near:
  # Data-dependent but not answer-dependent: remove one random destination per map.
  rng=np.random.default_rng(45971+n*100+L)
  for b in range(len(f)):
   for j in range(L):
    a,c=rng.choice(n,2,replace=False);f[b,j,a]=f[b,j,c]
  x=np.stack([xbits(ids,f[:,t]) for t in range(L)],1)
  y=np.broadcast_to(np.arange(n),(len(f),n)).copy()
  for t in range(L):y=np.take_along_axis(f[:,t],y,1)
 return ids,f,y,x
@torch.no_grad()
def audit(n,L,near=False):
 ids,f,y,x=generate(n,L,near);B=len(f);xs=torch.from_numpy(x);h=m.e(xs[:,0]);prev_f=f[:,0].copy();prev_p=run.read(m,h,xs[:,0]).argmax(-1).numpy();records=[];arr=[]
 for t in range(1,L):
  prior=h;h,s=compose_trace(h,xs[:,t]);s=s.numpy();a=s.argmax(-1)
  actual_q=prev_f;expected=np.take_along_axis(f[:,t],actual_q,1)
  own_expected=np.take_along_axis(f[:,t],prev_p,1)
  z=run.read(m,h,xs[:,0]);p=z.argmax(-1).numpy()
  margin=s[np.arange(B)[:,None],np.arange(n)[None,:],actual_q].copy();np.put_along_axis(s,actual_q[...,None],-np.inf,axis=2);margin-=s.max(-1)
  nr=h.norm(dim=-1).numpy();err=(p!=expected);qerr=(a!=actual_q)
  records.append(dict(t=t+1,head_score=True,query_correct=int((~qerr).sum()),query_correct_own=int((a==prev_p).sum()),query_whole=int((~qerr).all(1).sum()),read_correct=int((~err).sum()),read_whole=int((~err).all(1).sum()),correct_read_given_wrong_query=int((qerr & ~err).sum()),wrong_read_given_correct_query=int((~qerr & err).sum()),wrong_read_given_correct_previous=int(((prev_p==actual_q)&err).sum()),margin_median=float(np.median(margin)),margin_min=float(margin.min()),norm_mean=float(nr.mean()),mean_rank=float(np.mean([len(np.unique(a)) for a in expected]))))
  arr.append(dict(query=a,prev_truth=actual_q,prev_pred=prev_p,truth=expected,pred=p,margin=margin,norm=nr))
  prev_f=expected;prev_p=p
 qdis=run.forward(m,xs,'discrete',trace=True)[0].argmax(-1).numpy()
 print(n,L,near,'native',records[-1]['read_whole'],'discrete',int((qdis==y).all(1).sum()),'rank',records[-1]['mean_rank'],flush=True)
 # Witness of earliest error (correct previous model readout)
 witnesses=[]
 for k,r in enumerate(arr):
  msk=(r['prev_pred']==r['prev_truth'])&(r['pred']!=r['truth'])
  if msk.any():
   b,i=np.argwhere(msk)[0];witnesses.append(dict(t=k+2,b=int(b),i=int(i),id=int(ids[b,i]),maps=f[b].tolist(),history=[{a:float(v[b,i]) if a in ('margin','norm') else int(v[b,i]) for a,v in rr.items()} for rr in arr]))
   break
 raw={'ids':ids,'f':f,'y':y,'discrete':qdis}
 for k in arr[0]:raw[k]=np.stack([r[k] for r in arr],1)
 np.savez_compressed(OUT/f'audit_{n}_{L}_{near}.npz',**raw)
 return dict(n=n,L=L,near=near,records=records,discrete_exact=int((qdis==y).all(1).sum()),witnesses=witnesses)
r=[audit(n,32,False) for n in (16,64)]
(OUT/'asymmetry.json').write_text(json.dumps(r,indent=2)+'\n')
