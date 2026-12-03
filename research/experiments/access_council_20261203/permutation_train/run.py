from pathlib import Path
import argparse,hashlib,json,time,itertools
import numpy as np,torch
import baseline as r
from topk import enumerate_top
P=Path(__file__).resolve().parent;B=16;G=128;N=8;STEPS=500
WIDTHS=(4,6,8,16,64)
def evaluate(m):
 out={};raw={}
 for n in WIDTHS:
  for p in (1,2):
   for kind in ('cycle','random'):
    ids,f,y=r.bank(n,p,kind,128,731100+100*n+p+1000*(kind=='random'));a=r.pred(m,ids,f,p,torch.device('cpu'));key=f'{n}-{p}-{kind}';out[key]=int((a==y).all(1).sum())
    for k,v in [('ids',ids),('f',f),('y',y),('pred',a)]:raw[key+'_'+k]=v
  ids,f,g,y,yy=r.cfb(n,2,128,732100+100*n);a=r.pred(m,ids,f,2,torch.device('cpu'));b=r.pred(m,ids,g,2,torch.device('cpu'));key=f'{n}-p2-pair';out[key]=int(((a==y).all(1)&(b==yy).all(1)).sum())
  for k,v in [('ids',ids),('f',f),('g',g),('y',y),('yy',yy),('a',a),('b',b)]:raw[key+'_'+k]=v
 return out,raw
def exclusion():
 E=set()
 for n in WIDTHS:
  for p in (1,2):
   for kind in ('cycle','random'):
    ids,f,y=r.bank(n,p,kind,128,731100+100*n+p+1000*(kind=='random'));E.update(r.digest(ids,f,p))
  ids,f,g,y,yy=r.cfb(n,2,128,732100+100*n);E.update(r.digest(ids,f,2));E.update(r.digest(ids,g,2))
 for n in (4,6,8):
  ids,f,y=r.gen(np.random.default_rng(661015+n),128,n,2)
  for p in (1,2):E.update(r.digest(ids,f,p))
 return E
def proposals(logits,y,u,mode,perm,ar):
 ac=np.full((B,G,N),-1,np.int64);rw=np.zeros((B,G),np.uint8);ln=np.zeros(B,np.uint16);work=0
 for i in range(B):
  z=logits[i].astype(float)
  if mode.startswith('legal'):
   w=np.zeros(len(perm))
   for j in range(N):w+=z[j,perm[:,j]]
   if mode=='legal-unique': w+=ar.gumbel(size=len(w))
   index=np.argpartition(-w,G-1)[:G];index=index[np.argsort(-w[index],kind='stable')]
   it=(perm[k] for k in index);work+=len(perm)*N
  elif mode=='full-topk':
   it=enumerate_top(z,G)
  else:
   q=np.exp((z-z.max(-1,keepdims=True))/4);q/=q.sum(-1,keepdims=True);cdf=q.cumsum(-1)
   it=(np.minimum((u[i,j,:,None]>cdf).sum(-1),N-1) for j in range(G))
  for j,x in enumerate(it):
   if mode=='full-topk':x,h=x
   ac[i,j]=x;ln[i]=j+1;rw[i,j]=int(np.array_equal(x,y[i]))
   if rw[i,j]:break
  if mode=='full-topk':work+=h*N # each heap score sum, actual per-score N terms
  if mode=='T4-stop':work+=int(ln[i])*N
 return ac,rw,ln,work
def main():
 a=argparse.ArgumentParser();a.add_argument('--mode',choices=['full-topk','T4-stop','legal-topk','legal-unique'],required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--steps',type=int,default=STEPS);args=a.parse_args()
 torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.manual_seed(43)
 m=r.Model('static-key');ck=torch.load(P/'source.pt',weights_only=True,map_location='cpu');m.load_state_dict(ck['model']);assert r.sh(m)==ck['model_hash'];source=r.sh(m);temp=4 if args.mode=='T4-stop' else 1
 opt=torch.optim.AdamW(m.parameters(),lr=.001);rng=np.random.default_rng(783900);ar=np.random.default_rng(783901);gr=np.random.default_rng(783902);excluded=exclusion();out=args.out;out.mkdir(exist_ok=True,parents=True);start=time.monotonic();summary=[];snaps={};trainids=[];trainf=[];acts=np.empty((args.steps,2,B,G,N),np.uint8);rew=np.empty((args.steps,2,B,G),np.uint8);lengths=np.empty((args.steps,2,B),np.uint16);uh=hashlib.sha256();perm=np.asarray(list(itertools.permutations(range(N))),np.int16)
 for t in range(args.steps):
  ids,f,y2=r.gen(rng,B,N,2);y1=f
  while any(set(r.digest(ids,f,p))&excluded for p in (1,2)):ids,f,y2=r.gen(rng,B,N,2);y1=f
  u=ar.random((2,B,G,N));uh.update(u.tobytes());trainids.append(ids.copy());trainf.append(f.copy())
  z=m(torch.from_numpy(r.xbits(ids,f)),1,trace=True).transpose(0,1);zz=z.detach().numpy();ys=np.stack((y1,y2));scores=[];row=[];found=0
  for p in (0,1):
   tm=time.monotonic();ac,re,ln,work=proposals(zz[p],ys[p],u[p],args.mode,perm,gr);dt=time.monotonic()-tm;ok=re.any(1);idx=np.flatnonzero(ok);found+=int(ok.sum())
   grad=np.zeros((B,N,N),np.float64);native=np.exp((zz[p].astype(float)-zz[p].max(-1,keepdims=True))/temp);native/=native.sum(-1,keepdims=True)
   if len(idx):grad[idx]=(native[idx]-np.eye(N)[ac[idx,ln[idx]-1]])/temp
   scores.append(grad);acts[t,p]=np.where(ac<0,255,ac).astype(np.uint8);rew[t,p]=re;lengths[t,p]=ln
   identity=(ys[p]==np.arange(N)).all(1);q=(native[np.arange(B)[:,None],np.arange(N)[None],ys[p]]).prod(1)
   row.append(dict(successful_roots=int(ok.sum()),nonidentity_roots=int(ok[~identity].sum()),proposals=int(ln.sum()),q=float(q.mean()),q_nonidentity=float(q[~identity].mean()) if (~identity).any() else None,scoring_terms=int(work),sampler_seconds=dt))
   if t in (0,49,99,249,args.steps-1):
    key=f'{t}_{p}'
    for k,v in [('ids',ids),('f',f),('y',ys[p]),('logits',zz[p]),('actions',ac),('rewards',re),('lengths',ln),('unnormalized_gradient',grad)]:snaps[key+'_'+k]=v
  if found:
   g=np.stack(scores).astype(np.float32)/found;opt.zero_grad(set_to_none=True);z.backward(torch.from_numpy(g));opt.step()
  summary.append(row)
  if (t+1)%50==0:print(args.mode,t+1,'p2 found',sum(x[1]['nonidentity_roots'] for x in summary[-50:]),'proposals',sum(q['proposals'] for x in summary for q in x),'p2q',row[1]['q_nonidentity'],'sec',round(time.monotonic()-start,2),flush=True)
 ev,raw=evaluate(m);rep=dict(mode=args.mode,source=source,final=r.sh(m),physical_proposals=int(lengths.sum()),potential_proposals=args.steps*B*G*2,uniform_sha=uh.hexdigest(),root_sha=hashlib.sha256(np.asarray(trainids).tobytes()+np.asarray(trainf).tobytes()).hexdigest(),steps=args.steps,eval=ev,wall=time.monotonic()-start,torch=torch.__version__,totals=[{k:sum(q[p][k] for q in summary) for k in ('successful_roots','nonidentity_roots','proposals','scoring_terms','sampler_seconds')} for p in (0,1)])
 (out/'report.json').write_text(json.dumps(rep,indent=2)+'\n');(out/'history.json').write_text(json.dumps(summary,separators=(',',':'))+'\n');np.savez_compressed(out/'all_actions.npz',ids=np.asarray(trainids),f=np.asarray(trainf),actions=acts,reward=rew,lengths=lengths);np.savez_compressed(out/'snaps.npz',**snaps);np.savez_compressed(out/'eval.npz',**raw);torch.save(dict(model=m.state_dict(),model_hash=r.sh(m)),out/'final.pt');print('FINAL',rep,flush=True)
if __name__=='__main__':main()
