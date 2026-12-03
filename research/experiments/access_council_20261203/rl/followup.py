from pathlib import Path
import argparse,hashlib,json,time
import numpy as np,torch
import baseline as r
from sample import run
P=Path(__file__).resolve().parent;B=16;G=128;N=6;STEPS=500
MODES=('failure-IS','ordinary-IS','failure-GRPO')
def evaluate(m):
 out={};raw={}
 for n in (4,6,16,64):
  for p in (1,2):
   for kind in ('cycle','random'):
    ids,f,y=r.bank(n,p,kind,128,731100+100*n+p+1000*(kind=='random'));a=r.pred(m,ids,f,p,torch.device('cpu'));key=f'{n}-{p}-{kind}';out[key]=int((a==y).all(1).sum())
    for k,v in [('ids',ids),('f',f),('y',y),('pred',a)]:raw[key+'_'+k]=v
  ids,f,g,y,yy=r.cfb(n,2,128,732100+100*n);a=r.pred(m,ids,f,2,torch.device('cpu'));b=r.pred(m,ids,g,2,torch.device('cpu'));key=f'{n}-p2-pair';out[key]=int(((a==y).all(1)&(b==yy).all(1)).sum())
  for k,v in [('ids',ids),('f',f),('g',g),('y',y),('yy',yy),('a',a),('b',b)]:raw[key+'_'+k]=v
 return out,raw
def exclusion():
 E=set()
 for n in (4,6,16,64):
  for p in (1,2):
   for kind in ('cycle','random'):
    ids,f,y=r.bank(n,p,kind,128,731100+100*n+p+1000*(kind=='random'));E.update(r.digest(ids,f,p))
  ids,f,g,y,yy=r.cfb(n,2,128,732100+100*n);E.update(r.digest(ids,f,2));E.update(r.digest(ids,g,2))
 for n in (4,6):
  ids,f,y=r.gen(np.random.default_rng(661015+n),128,n,2)
  for p in (1,2):E.update(r.digest(ids,f,p))
 return E
def adv_exact(reward):
 # Independent half histories; baseline from other branch independent of this branch's actions.
 rr=reward.reshape(B,2,G//2).astype(np.float64);future=rr[:,:,::-1].cumsum(2)[:,:,::-1]
 return ((future-future[:,::-1])/(G//2)).reshape(B,G)
def adv_grpo(reward):
 q=reward.astype(float);return (q-q.mean(1,keepdims=True))/(q.std(1,keepdims=True)+1e-8)
def main():
 a=argparse.ArgumentParser();a.add_argument('--mode',choices=MODES,required=True);a.add_argument('--out',type=Path,required=True);args=a.parse_args()
 torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.manual_seed(43)
 pristine=r.Model('static-key');m=r.Model('static-key');ck=torch.load(P/'source.pt',weights_only=True,map_location='cpu');m.load_state_dict(ck['model']);assert r.sh(m)==ck['model_hash'];source=r.sh(m)
 if args.mode=='pristine':m.load_state_dict(pristine.state_dict())
 elif args.mode=='reset':
  st=m.state_dict()
  for k,v in pristine.state_dict().items():
   if k.startswith(('outnorm.','outq.','outk.')):st[k]=v
  m.load_state_dict(st)
 initial=r.sh(m);temp=4 if args.mode=='T4' else 1;kind=1 if args.mode.startswith('failure') else 0
 opt=torch.optim.AdamW(m.parameters(),lr=.001);rng=np.random.default_rng(783900);ar=np.random.default_rng(783901);excluded=exclusion();out=args.out;out.mkdir(exist_ok=True,parents=True);start=time.monotonic();summary=[];snaps={};trainids=[];trainf=[];trainacts=np.empty((STEPS,2,B,G,N),np.uint8);trainrew=np.empty((STEPS,2,B,G),np.uint8);uh=hashlib.sha256()
 for t in range(STEPS):
  ids,f,y2=r.gen(rng,B,N,2);y1=f
  while any(set(r.digest(ids,f,p))&excluded for p in (1,2)):ids,f,y2=r.gen(rng,B,N,2);y1=f
  u=ar.random((2,B,G,N));uh.update(u.tobytes());trainids.append(ids.copy());trainf.append(f.copy())
  z=m(torch.from_numpy(r.xbits(ids,f)),1,trace=True).transpose(0,1);zz=z.detach().numpy();ys=np.stack((y1,y2));scores=[];row=[]
  for p in (0,1):
   tm=time.monotonic();ac,mar,re,logmass,count=run(zz[p],u[p],ys[p],kind,temp);dt=time.monotonic()-tm
   native=np.exp(zz[p].astype(float)-zz[p].max(-1,keepdims=True));native/=native.sum(-1,keepdims=True)
   if args.mode.endswith('-IS'):
    adv=re.astype(float)*np.exp(logmass)
    score_marg=native[:,None]
   else:
    adv=adv_grpo(re);score_marg=mar
   one=np.eye(N,dtype=np.float64)[ac];grad=((score_marg-one)*adv[:,:,None,None]).sum(1)/(2*B*G*temp)
   assert np.isfinite(grad).all();scores.append(grad.astype(np.float32));trainacts[t,p]=ac;trainrew[t,p]=re
   identity=(ys[p]==np.arange(N)).all(1);marg_native=np.exp(zz[p].astype(float)-zz[p].max(-1,keepdims=True));marg_native/=marg_native.sum(-1,keepdims=True)
   q=marg_native[np.arange(B)[:,None],np.arange(N)[None],ys[p]].prod(1)
   row.append(dict(success=int(re.sum()),nonidentity=int(re[~identity].sum()),mixed=int(((re.sum(1)>0)&(re.sum(1)<G)).sum()),nonidentity_groups=int((re[~identity].sum(1)>0).sum()),q=float(q.mean()),q_nonidentity=float(q[~identity].mean()) if (~identity).any() else None,trie=int(count[0]),rowdraws=int(count[1]),excluded=int(count[2]),sampler_seconds=dt,mean_abs_adv=float(np.abs(adv).mean()),min_allowed_logmass=float(logmass.min()),grad_norm=float(np.linalg.norm(grad)),positive_event_weight=float((np.exp(logmass)*re).sum()),positive_nonidentity_weight=float((np.exp(logmass[~identity])*re[~identity]).sum()),positive_event_underflow=int(((np.exp(logmass)==0)&(re!=0)).sum()),float32_grad_zero=int(((grad.astype(np.float32)==0)&(grad!=0)).sum()),mean_success_logmass=float(logmass[re!=0].mean()) if re.any() else None))
   if t in (0,49,99,249,499):
    key=f'{t}_{p}'
    for k,v in [('ids',ids),('f',f),('y',ys[p]),('logits',zz[p]),('uniform',u[p]),('actions',ac),('rewards',re),('marg',mar),('logmass',logmass),('adv',adv),('gradient',grad)]:snaps[key+'_'+k]=v
  opt.zero_grad(set_to_none=True);z.backward(torch.from_numpy(np.stack(scores)));opt.step();summary.append(row)
  if (t+1)%50==0:print(args.mode,t+1,'p2 nonid',sum(x[1]['nonidentity'] for x in summary[-50:]),'p1',sum(x[0]['success'] for x in summary[-50:]),'p2q',row[1]['q_nonidentity'],'sec',round(time.monotonic()-start,2),flush=True)
 ev,raw=evaluate(m);rep=dict(mode=args.mode,source=source,initial=initial,final=r.sh(m),physical_proposals=STEPS*B*G*2,uniform_sha=uh.hexdigest(),root_sha=hashlib.sha256(np.asarray(trainids).tobytes()+np.asarray(trainf).tobytes()).hexdigest(),steps=STEPS,eval=ev,wall=time.monotonic()-start,torch=torch.__version__,totals=[{k:sum(q[p][k] for q in summary) for k in ('success','nonidentity','mixed','nonidentity_groups','trie','rowdraws','excluded','sampler_seconds')} for p in (0,1)])
 (out/'report.json').write_text(json.dumps(rep,indent=2)+'\n');(out/'history.json').write_text(json.dumps(summary,separators=(',',':'))+'\n');np.savez_compressed(out/'all_actions.npz',ids=np.asarray(trainids),f=np.asarray(trainf),actions=trainacts,reward=trainrew);np.savez_compressed(out/'snaps.npz',**snaps);np.savez_compressed(out/'eval.npz',**raw);torch.save(dict(model=m.state_dict(),model_hash=r.sh(m)),out/'final.pt');print('FINAL',rep,flush=True)
if __name__=='__main__':main()
