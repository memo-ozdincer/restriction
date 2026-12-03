import argparse,os,time,json,hashlib,math,sys
from pathlib import Path
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
N=4;A=np.array([(i,j) for i in range(N) for j in range(N) if i!=j],np.int64);I=sum(1<<(5*i) for i in range(N));SIZE=1<<(N*N);D=48;LOOPS=4
def graph():
 dist=np.full(SIZE,255,np.uint8);dist[I]=0;q=[I]
 for x in q:
  for i,j in A:
   y=x^(((x>>(N*int(i)))&15)<<(N*int(j)))
   if dist[y]==255:dist[y]=dist[x]+1;q.append(y)
 assert len(q)==20160
 states=np.asarray(q,np.int64);d=dist[states].astype(np.int32);look=np.full(SIZE,-1,np.int32);look[states]=np.arange(len(states));T=look[np.stack([states^(((states>>(N*i))&15)<<(N*j)) for i,j in A],1)]
 assert (T>=0).all()
 return states,d,T
def world_initial_holdout():
 # No distance labels enter trainer. Enumerate group via legal moves, then choose fixed roots.
 states,_,_=graph();rng=np.random.default_rng(178920);return np.sort(rng.choice(states[1:],512,replace=False))
class Policy(nn.Module):
 def __init__(self):
  super().__init__();self.embed=nn.Linear(4,D);self.pos=nn.Parameter(torch.randn(4,D)*.1);self.ln1=nn.LayerNorm(D);self.qkv=nn.Linear(D,D*3);self.proj=nn.Linear(D,D);self.ln2=nn.LayerNorm(D);self.ff=nn.Sequential(nn.Linear(D,2*D),nn.GELU(),nn.Linear(2*D,D));self.out=nn.Sequential(nn.LayerNorm(4*D),nn.Linear(4*D,len(A)))
 def all_depths(self,state,loops):
  bits=((state[:,None]>>torch.arange(16,device=state.device))&1).float().reshape(-1,4,4);x=self.embed(bits)+self.pos;h=x;z=[]
  for l in range(loops):
   y=self.ln1(h);q,k,v=self.qkv(y).reshape(-1,4,3,4,D//4).permute(2,0,3,1,4);att=F.scaled_dot_product_attention(q,k,v).transpose(1,2).reshape(-1,4,D);h=h+self.proj(att);h=h+self.ff(self.ln2(h))+x*.2;z.append(self.out(h.flatten(1)))
  return z
 def forward(self,s,loops=LOOPS):return self.all_depths(s,loops)[-1]
def jsondump(p,x):Path(p).write_text(json.dumps(x,indent=2,default=lambda v:v.item()))
def save_ck(path,model):
 np.savez_compressed(path,**{k:v.detach().cpu().numpy() for k,v in model.state_dict().items()})
def load_ck(path,model,dev):
 f=np.load(path,allow_pickle=False);model.load_state_dict({k:torch.from_numpy(f[k]).to(dev) for k in f.files})
def train(args):
 out=Path(args.out);out.mkdir(exist_ok=True,parents=True);dev=torch.device(args.device);torch.manual_seed(args.seed);torch.set_num_threads(2);rng=np.random.default_rng(args.seed);gen=torch.Generator(device=dev).manual_seed(args.seed+3);model=Policy().to(dev);opt=torch.optim.Adam(model.parameters(),lr=.0007);aa=torch.from_numpy(A).to(dev);hold=world_initial_holdout();holdmask=np.zeros(SIZE,bool);holdmask[hold]=True;holdmask_t=torch.from_numpy(holdmask).to(dev);np.save(out/'holdout.npy',hold);save_ck(out/'ck0.npz',model)
 def mv(s,a):return s^(((s>>(4*aa[a,0]))&15)<<(4*aa[a,1]))
 H=12;G=args.groups;R=8;B=G*R;stat=[];raw=[];now=time.monotonic();os.environ['OMP_NUM_THREADS']='2'
 for u in range(args.updates):
  lev=2 if u<200 else 4 if u<600 else 8
  # Generate native reachable resets, avoid I and fixed heldout root IDs only.
  roots=torch.zeros(G,dtype=torch.long,device=dev)+I;pending=torch.ones(G,dtype=torch.bool,device=dev)
  while pending.any():
   count=int(pending.sum());s=torch.full((count,),I,dtype=torch.long,device=dev);lengths=torch.randint(1,lev+1,(count,),device=dev,generator=gen)
   for t in range(lev):s=torch.where(lengths>t,mv(s,torch.randint(0,12,(count,),device=dev,generator=gen)),s)
   roots[pending]=s;pending=(roots==I)|holdmask_t[roots]
  s=roots.repeat_interleave(R);live=torch.ones(B,dtype=torch.bool,device=dev);epstates=[];epacts=[];epp=[];epuse=[];length=torch.zeros(B,dtype=torch.long,device=dev)
  with torch.no_grad():
   for t in range(H):
    logits=model(s);p=logits.softmax(-1);a=torch.multinomial(p,1,generator=gen).squeeze(-1);epstates.append(s);epacts.append(a);epuse.append(live);epp.append(p.gather(1,a[:,None]).squeeze(1));length+=live;s=torch.where(live,mv(s,a),s);live=live&(s!=I)
   rew=torch.where(live,0.,(13-length).float()/12);r=rew.reshape(G,R);adv=((r-r.mean(1,keepdim=True))/(r.std(1,unbiased=False,keepdim=True)+1e-6)).flatten();st=torch.stack(epstates);ac=torch.stack(epacts);mask=torch.stack(epuse);p0=torch.stack(epp)
  wt=adv.expand(H,B)*mask;flatstates=st.flatten();flata=ac.flatten();flatw=wt.flatten();ids=torch.where(flatw!=0)[0];opt.zero_grad(set_to_none=True);lossval=0.
  for chunk in ids.split(1024):
   z=model(flatstates[chunk]);lp=F.log_softmax(z,-1).gather(1,flata[chunk,None]).squeeze(1);loss=-(lp*flatw[chunk]).sum()/B;loss.backward();lossval+=float(loss.detach())
  if len(ids):opt.step()
  succ=~live;record=[u,lev,int(succ.sum()),int(mask.sum()),int((r.std(1,unbiased=False)>0).sum()),float(rew.mean()),float(length[succ].float().mean()) if succ.any() else 0.,int((holdmask_t[st]&mask).sum()),int(len(ids)),lossval];stat.append(record)
  raw.append((st.cpu().numpy().astype(np.uint16),ac.cpu().numpy().astype(np.uint8),mask.cpu().numpy(),p0.cpu().numpy(),rew.cpu().numpy(),adv.cpu().numpy(),roots.cpu().numpy().astype(np.uint16)))
  if (u+1)%100==0 or u+1 in (args.updates,200,600,1000,1600):
   print('train',u+1,record,'last100 success',np.mean([x[2] for x in stat[-100:]])/B,'seconds',time.monotonic()-now,flush=True)
   np.savez_compressed(out/f'raw_{u+1}.npz',states=np.stack([x[0] for x in raw]),actions=np.stack([x[1] for x in raw]),valid=np.stack([x[2] for x in raw]),prob=np.stack([x[3] for x in raw]),reward=np.stack([x[4] for x in raw]),adv=np.stack([x[5] for x in raw]),roots=np.stack([x[6] for x in raw]));raw=[]
   jsondump(out/'train.json',dict(columns=['update','reset_max','success','decisions','mixed_groups','mean_reward','successful_length','heldout_intermediate_hits','gradient_decisions','loss'],records=stat,args=vars(args),parameters=sum(p.numel() for p in model.parameters()),elapsed=time.monotonic()-now,torch=torch.__version__,device=str(dev)))
  if u+1 in (200,600,1000,1600,args.updates):save_ck(out/f'ck{u+1}.npz',model)
def probs(z,temp=1):
 z=z.astype(np.float64)/temp;p=np.exp(z-z.max(-1,keepdims=True));return p/p.sum(-1,keepdims=True)
def fixed_dp(p,d,T,kmax=2):
 v=np.zeros((len(d),kmax+1));v[d==0]=1;good=d[T]==d[:,None]-1
 for dist in range(1,d.max()+1):
  ix=np.where(d==dist)[0];tt=T[ix];g=good[ix]
  for k in range(kmax+1):
   q=(p[ix]*v[tt,k]*g).sum(1)
   if k:q=np.maximum(q,np.where(g,v[tt,k-1],0).max(1))
   v[ix,k]=q
 return v
def depth_dp(p,d,T):
 n=len(d);B=8*int(d.max());v=np.zeros((n,B+1));chosen=np.zeros((n,B+1),np.uint8);v[d==0]=1;good=d[T]==d[:,None]-1
 for dd in range(1,d.max()+1):
  ids=np.where(d==dd)[0];t=T[ids];g=good[ids]
  for b in range(dd,B+1):
   best=np.zeros(len(ids));who=np.zeros(len(ids),np.uint8)
   for L in range(1,min(len(p),b-dd+1)+1):
    value=(p[L-1,ids]*v[t,b-L]*g).sum(1);m=value>best;best[m]=value[m];who[m]=L
   v[ids,b]=best;chosen[ids,b]=who
 return v,chosen
def eval_ck(args,path,states,d,T,hold):
 dev=torch.device(args.device);model=Policy().to(dev);load_ck(path,model,dev);torch.set_num_threads(2);model.eval();out=Path(args.out);now=time.monotonic()
 with torch.no_grad():
  zs=np.concatenate([torch.stack(model.all_depths(torch.from_numpy(s).to(dev),16)).cpu().numpy() for s in np.array_split(states,math.ceil(len(states)/512))],1)
 p=probs(zs);vs=np.stack([fixed_dp(pp,d,T) for pp in p]);u=fixed_dp(np.full_like(p[0],1/12),d,T);temp={str(t):fixed_dp(probs(zs[3],t),d,T) for t in (2,4)};mix=fixed_dp(p[:7].mean(0),d,T);v,ch=depth_dp(p,d,T);look={int(s):i for i,s in enumerate(states)};ix=np.array([look[int(s)] for s in hold]);ar=np.arange(len(d));budget={str(m):v[ar,m*d] for m in (2,4,8)}
 # compare all graph, heldout roots. Greedy success within 12 gates, exact optimum.
 greedy=np.argmax(p,axis=-1);greedy_len=np.full((16,len(d)),99)
 for L in range(16):
  st=ar.copy();done=d==0;greedy_len[L,done]=0
  for t in range(1,13):
   st=np.where(done,st,T[st,greedy[L,st]]);m=(d[st]==0)&~done;greedy_len[L,m]=t;done|=m
 summary={}
 for name,ids in [('all',ar[1:]),('holdout',ix)]:
  summary[name]=dict(n=len(ids),q012_by_depth=vs[:,ids].mean(1).tolist(),greedy_solve=(greedy_len[:,ids]<99).mean(1).tolist(),greedy_optimal=(greedy_len[:,ids]==d[ids]).mean(1).tolist(),uniform=u[ids].mean(0).tolist(),temperature={k:vv[ids].mean(0).tolist() for k,vv in temp.items()},mixture_decision=mix[ids].mean(0).tolist(),mixture_trajectory=vs[:7,ids].mean((0,1)).tolist(),hard_budget={str(m):dict(adaptive=float(budget[str(m)][ids].mean()),best_fixed_per_root=float(vs[:m,ids,0].max(0).mean()),best_fixed_global=float(vs[:m,ids,0].mean(1).max()),adaptive_only=int(((budget[str(m)][ids]>.9)&(vs[:m,ids,0].max(0)<.1)).sum())) for m in (2,4,8)})
 # select all strong adaptive gain roots and top20 differences (not train)
 dif=budget['4'][ix]-vs[:4,ix,0].max(0);sel=np.unique(np.r_[ix[np.where((budget['4'][ix]>.9)&(vs[:4,ix,0].max(0)<.1))[0]],ix[np.argsort(dif)[-20:]]]);witness=[]
 for root in sel:
  i=int(root);b=4*int(d[i]);steps=[];orig=int(states[i]);mat=np.array([[(orig>>(4*j+k))&1 for k in range(4)] for j in range(4)],np.uint8)
  while d[i]>0:
   ll=int(ch[i,b]);assert ll>0;good=d[T[i]]==d[i]-1;score=p[ll-1,i]*v[T[i],b-ll]*good;a=int(score.argmax());s,t=A[a];mat[t]^=mat[s];steps.append(dict(state=int(states[i]),budget=b,depth=ll,gate=[int(s),int(t)],prob_by_depth=p[:,i,a].tolist(),rank_by_depth=(p[:,i]>p[:,i,a,None]).sum(1).tolist(),q_fixed=vs[:,i,0].tolist()));b-=ll;i=int(T[i,a])
  assert np.array_equal(mat,np.eye(4,dtype=np.uint8));assert len(steps)==d[root]
  witness.append(dict(root=orig,d=int(d[root]),q_budget4=float(budget['4'][root]),q_fixed_by_depth=vs[:,root,0].tolist(),steps=steps))
 tag=Path(path).stem;jsondump(out/f'{tag}_audit.json',dict(summary=summary,witnesses=witness,elapsed=time.monotonic()-now,checkpoint_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest()));np.savez_compressed(out/f'{tag}_audit.npz',states=states,d=d,T=T,logits=zs,vs=vs,vbudget=v,depth_choice=ch,greedy_len=greedy_len,holdout=hold)
 print('audit',tag,summary['holdout']['hard_budget'],'q4',summary['holdout']['q012_by_depth'][3],'greedy',summary['holdout']['greedy_solve'][3],flush=True)
def evaluate(args):
 states,d,T=graph();out=Path(args.out);hold=np.load(out/'holdout.npy',allow_pickle=False)
 for path in sorted((p for p in out.glob('ck[0-9]*.npz') if p.stem[2:].isdigit()),key=lambda p:int(p.stem[2:])):
  if path.stem.endswith('_audit'):continue
  eval_ck(args,path,states,d,T,hold)
if __name__=='__main__':
 P=argparse.ArgumentParser();P.add_argument('--out',required=True);P.add_argument('--device',default='cpu');P.add_argument('--updates',type=int,default=1600);P.add_argument('--groups',type=int,default=32);P.add_argument('--seed',type=int,default=178921);P.add_argument('--mode',choices=['train','eval','both'],default='both');a=P.parse_args()
 if a.mode in ('train','both'):train(a)
 if a.mode in ('eval','both'):evaluate(a)
