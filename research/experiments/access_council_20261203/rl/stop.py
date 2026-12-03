from pathlib import Path
import argparse,hashlib,json,time
import numpy as np,torch
import baseline as r
from train import evaluate,exclusion,B,G,N,STEPS
from sample_stop import run
P=Path(__file__).resolve().parent
def main():
 a=argparse.ArgumentParser();a.add_argument('--mode',choices=['failure-stop','ordinary-stop','T4-stop'],required=True);a.add_argument('--out',type=Path,required=True);args=a.parse_args()
 torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.manual_seed(43);m=r.Model('static-key');ck=torch.load(P/'source.pt',weights_only=True,map_location='cpu');m.load_state_dict(ck['model']);assert r.sh(m)==ck['model_hash'];source=r.sh(m);temp=4 if args.mode=='T4-stop' else 1;kind=1 if args.mode=='failure-stop' else 0
 opt=torch.optim.AdamW(m.parameters(),lr=.001);rng=np.random.default_rng(783900);ar=np.random.default_rng(783901);excluded=exclusion();out=args.out;out.mkdir(exist_ok=True,parents=True);start=time.monotonic();summary=[];snaps={};trainids=[];trainf=[];acts=np.empty((STEPS,2,B,G,N),np.uint8);rew=np.empty((STEPS,2,B,G),np.uint8);lengths=np.empty((STEPS,2,B),np.uint16);uh=hashlib.sha256()
 for t in range(STEPS):
  ids,f,y2=r.gen(rng,B,N,2);y1=f
  while any(set(r.digest(ids,f,p))&excluded for p in (1,2)):ids,f,y2=r.gen(rng,B,N,2);y1=f
  u=ar.random((2,B,G,N));uh.update(u.tobytes());trainids.append(ids.copy());trainf.append(f.copy())
  z=m(torch.from_numpy(r.xbits(ids,f)),1,trace=True).transpose(0,1);zz=z.detach().numpy();ys=np.stack((y1,y2));scores=[];row=[];found=0
  for p in (0,1):
   tm=time.monotonic();ac,re,logmass,ln,count=run(zz[p],u[p],ys[p],kind,temp);dt=time.monotonic()-tm;ok=re.any(1);idx=np.flatnonzero(ok);fnd=re.sum(1);found+=int(fnd.sum())
   grad=np.zeros((B,N,N),np.float64);native=np.exp((zz[p].astype(float)-zz[p].max(-1,keepdims=True))/temp);native/=native.sum(-1,keepdims=True)
   if len(idx):grad[idx]=(native[idx]-np.eye(N)[ac[idx,ln[idx]-1]])/temp
   scores.append(grad);acts[t,p]=np.where(ac<0,255,ac).astype(np.uint8);rew[t,p]=re;lengths[t,p]=ln
   identity=(ys[p]==np.arange(N)).all(1);q=(native[np.arange(B)[:,None],np.arange(N)[None],ys[p]]).prod(1)
   row.append(dict(successful_roots=int(ok.sum()),nonidentity_roots=int(ok[~identity].sum()),proposals=int(ln.sum()),q=float(q.mean()),q_nonidentity=float(q[~identity].mean()) if (~identity).any() else None,trie=int(count[0]),rowdraws=int(count[1]),excluded=int(count[2]),sampler_seconds=dt,mean_first_hit=float(ln[ok].mean()) if ok.any() else None,min_allowed_logmass=float(np.nanmin(logmass))))
   if t in (0,49,99,249,499):
    key=f'{t}_{p}'
    for k,v in [('ids',ids),('f',f),('y',ys[p]),('logits',zz[p]),('uniform',u[p]),('actions',ac),('rewards',re),('lengths',ln),('logmass',logmass),('unnormalized_gradient',grad)]:snaps[key+'_'+k]=v
  if found:
   g=np.stack(scores).astype(np.float32)/found;opt.zero_grad(set_to_none=True);z.backward(torch.from_numpy(g));opt.step()
  summary.append(row)
  if (t+1)%50==0:print(args.mode,t+1,'p2 found',sum(x[1]['nonidentity_roots'] for x in summary[-50:]),'proposals',sum(q['proposals'] for x in summary for q in x),'p2q',row[1]['q_nonidentity'],'sec',round(time.monotonic()-start,2),flush=True)
 ev,raw=evaluate(m);rep=dict(mode=args.mode,source=source,final=r.sh(m),physical_proposals=int(lengths.sum()),potential_proposals=STEPS*B*G*2,uniform_sha=uh.hexdigest(),root_sha=hashlib.sha256(np.asarray(trainids).tobytes()+np.asarray(trainf).tobytes()).hexdigest(),steps=STEPS,eval=ev,wall=time.monotonic()-start,torch=torch.__version__,totals=[{k:sum(q[p][k] for q in summary) for k in ('successful_roots','nonidentity_roots','proposals','trie','rowdraws','excluded','sampler_seconds')} for p in (0,1)])
 (out/'report.json').write_text(json.dumps(rep,indent=2)+'\n');(out/'history.json').write_text(json.dumps(summary,separators=(',',':'))+'\n');np.savez_compressed(out/'all_actions.npz',ids=np.asarray(trainids),f=np.asarray(trainf),actions=acts,reward=rew,lengths=lengths);np.savez_compressed(out/'snaps.npz',**snaps);np.savez_compressed(out/'eval.npz',**raw);torch.save(dict(model=m.state_dict(),model_hash=r.sh(m)),out/'final.pt');print('FINAL',rep,flush=True)
if __name__=='__main__':main()
