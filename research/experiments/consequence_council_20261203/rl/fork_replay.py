import argparse,hashlib,json,time
from pathlib import Path
import numpy as np, torch
import baseline as r
import run as u
B,G,N=u.B,u.G,u.N
PREFIXES=('e.','key.','block.')
def core_sha(m):
 h=hashlib.sha256()
 for k,v in sorted(m.state_dict().items()):
  if k.startswith(PREFIXES):h.update(k.encode()+v.detach().numpy().tobytes())
 return h.hexdigest()
@torch.no_grad()
def head_retrieval(m,n=64):
 out={}
 for kind in ('cycle','random'):
  ids,f,y=u.bank(n,2,kind);x=torch.from_numpy(r.xbits(ids,f));a=m.block.n1(m.e(x));k=m.block.nk(m.key(x[...,:r.K]));b,n,d=a.shape
  q=m.block.q(a).reshape(b,n,r.HEADS,d//r.HEADS).transpose(1,2)
  key=m.block.k(k).reshape(b,n,r.HEADS,d//r.HEADS).transpose(1,2)
  pr=(q@key.transpose(-1,-2)).argmax(-1).numpy();g=pr==f[:,None]
  out[kind]={'exact_rows_per_head':g.sum((0,2)).tolist(),'whole_per_head':g.all(-1).sum(0).tolist(),'rows':len(f)*n}
 return out
def main():
 a=argparse.ArgumentParser();a.add_argument('--source',required=True,type=Path);a.add_argument('--seed',type=int,required=True);a.add_argument('--mode',choices=['continue','freeze','reset-freeze','reset-all','pristine'],required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--expected',type=Path,required=True);args=a.parse_args()
 torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.manual_seed(args.seed)
 base=r.Model('static-key');m=r.Model('static-key');ck=torch.load(args.source/'model.pt',weights_only=True,map_location='cpu');m.load_state_dict(ck['model']);assert r.sh(m)==ck['model_hash'];source_sha=r.sh(m);source_core=core_sha(m)
 source_eval,source_raw=u.evaluate(m,ns=(4,6,8,16,64));source_retrieval=head_retrieval(m)
 if args.mode=='pristine':m.load_state_dict(base.state_dict())
 elif args.mode.startswith('reset'):
  state=m.state_dict()
  for k,v in base.state_dict().items():
   if not k.startswith(PREFIXES):state[k]=v
  m.load_state_dict(state)
 if args.mode in ('freeze','reset-freeze'):
  for k,v in m.named_parameters():
   if k.startswith(PREFIXES):v.requires_grad_(False)
 init=r.sh(m);core_init=core_sha(m);opt=torch.optim.AdamW([p for p in m.parameters() if p.requires_grad],lr=.001);rng=np.random.default_rng(773700+args.seed);ar=np.random.default_rng(773800+args.seed)
 args.out.mkdir(exist_ok=True,parents=True);history=[];snap={};start=time.time();datahash=hashlib.sha256();uniformhash=hashlib.sha256()
 heldout=set()
 for n in (4,6,8,16,64):
  for p in (1,2):
   for kind in ('cycle','random'):
    ids,f,y=u.bank(n,p,kind);heldout.update(r.digest(ids,f,p))
  ids,f,g,y,yy=r.cfb(n,2,128,642100+100*n);heldout.update(r.digest(ids,f,2));heldout.update(r.digest(ids,g,2))
 timeline=[];first_example=None
 for t in range(500):
  if t%10==0:timeline.append(dict(t=t,head=head_retrieval(m),native=u.evaluate(m,ns=(4,64))[0]))
  ids,f,y2=r.gen(rng,B,N,2);y1=f
  while any(set(r.digest(ids,f,p))&heldout for p in (1,2)):ids,f,y2=r.gen(rng,B,N,2);y1=f
  datahash.update(ids.tobytes()+f.tobytes());U=ar.random((2,B,G,N),dtype=np.float32);uniformhash.update(U.tobytes())
  x=torch.from_numpy(r.xbits(ids,f));y=torch.from_numpy(np.stack((y1,y2)))
  z=m(x,1,trace=True).transpose(0,1).log_softmax(-1);aa=[];rr=[]
  for i in range(2):
   act,rew=u.sample(z[i].detach(),y[i],torch.from_numpy(U[i]));aa.append(act);rr.append(rew)
  adv=[u.advantage(w) for w in rr];loss=sum(u.score(z[i],aa[i],adv[i]) for i in range(2))/2
  with torch.no_grad():
   q=z.gather(-1,y[...,None]).squeeze(-1).sum(-1).exp()
   sr=torch.stack(rr).sum(-1);mixed=(sr>0)&(sr<G);identity=np.all(y2==np.arange(N),axis=1)
   if first_example is None:
    hits=np.argwhere((rr[1].numpy()>0)&(~identity[:,None]))
    if len(hits):
     i,j=map(int,hits[0]);first_example=dict(t=t,root=i,rollout=j,ids=ids[i].tolist(),f=f[i].tolist(),y=y2[i].tolist(),sample=aa[1][i,j].tolist(),q=float(q[1,i]))
   history.append([float(q[0].mean()),float(q[1].mean()),int(sr[0].sum()),int(sr[1].sum()),int(mixed[0].sum()),int(mixed[1].sum()),int(sr[1,~identity].sum())])
   if t%50==0 or t==499:
    for k,v in [('ids',ids),('f',f),('y',y.numpy()),('actions',torch.stack(aa).numpy().astype(np.uint8)),('rewards',torch.stack(rr).numpy().astype(np.uint8)),('uniform',U)]:
     snap[f'{t}_{k}']=v
  opt.zero_grad(set_to_none=True);loss.backward();opt.step()
  if (t+1)%100==0:print(args.mode,args.seed,t+1,np.mean(history[-100:],axis=0).tolist(),flush=True)
 core_final=core_sha(m)
 if args.mode in ('freeze','reset-freeze'):assert core_init==core_final==source_core
 ev,raw=u.evaluate(m,ns=(4,6,8,16,64));ret=head_retrieval(m)
 timeline.append(dict(t=500,head=ret,native=ev))
 exp=json.loads((args.expected/'report.json').read_text());assert exp['final_sha']==r.sh(m);assert exp['eval']==ev
 with np.load(args.expected/'raw.npz') as expected:
  assert np.array_equal(expected['history'],np.asarray(history))
  for k,v in snap.items():assert np.array_equal(expected[k],v),k
 (args.out/'timeline.json').write_text(json.dumps(dict(timeline=timeline,first_nonidentity_reward=first_example,exact_archive_replay=True,history=history),indent=2)+'\n')
 rep=dict(mode=args.mode,seed=args.seed,source=str(args.source),source_sha=source_sha,source_core=source_core,init_sha=init,core_init=core_init,core_final=core_final,final_sha=r.sh(m),trainable=sum(p.numel() for p in m.parameters() if p.requires_grad),source_eval=source_eval,eval=ev,source_retrieval=source_retrieval,retrieval=ret,data_sha=datahash.hexdigest(),uniform_sha=uniformhash.hexdigest(),physical_proposals=2*B*G*500,runtime=time.time()-start,torch=torch.__version__)
 (args.out/'report.json').write_text(json.dumps(rep,indent=2)+'\n');np.savez_compressed(args.out/'eval.npz',**raw);np.savez_compressed(args.out/'source_eval.npz',**source_raw);np.savez_compressed(args.out/'raw.npz',**snap,history=np.asarray(history));torch.save({'model':m.state_dict(),'model_hash':r.sh(m)},args.out/'model.pt')
 print('FINAL',rep,flush=True)
if __name__=='__main__':main()
