import argparse,copy,importlib.util,json,hashlib,time
from pathlib import Path
import numpy as np
import torch
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('treebase',HERE.parent/'run.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
K,B,G=r.K,r.B,r.G
def make(seed,out):
 m=r.Model(seed);m.load_state_dict(torch.load(out/'zero_initial.pt',weights_only=True,map_location='cpu')['model'])
 for p in m.core.parameters(): p.requires_grad_(False)
 opt=torch.optim.Adam([m.codes,*m.route.parameters()],lr=.003)
 return m,opt
def data(z,u):
 h=int(z['h'][u]);x=r.to(z['x'][u]);y=r.to(z['y'][u]);batch=x.repeat_interleave(G,0);act=r.to(z['actions'][u,:,:h+1]);uniforms=r.to(z['u'][u,:,:h+1]);adv=r.to(z['adv'][u].reshape(-1))
 return h,x,y,batch,act,uniforms,adv
@torch.no_grad()
def tree(m,x,y,h):
 p,Q,cond,mix=m.tree(x,y,h)
 # Independent probability recurrence and all-mass check in double NumPy.
 pp=[a.double().numpy() for a in p];qq=[a.double().numpy() for a in Q]
 maxerr=0.
 for i in range(h):
  c=pp[i+1].reshape(len(x),K**i,K)/pp[i][...,None]
  e=np.max(np.abs(qq[i]-(c*qq[i+1].reshape(len(x),K**i,K)).sum(-1)))
  maxerr=max(maxerr,float(e),float(np.abs(pp[i+1].sum(1)-1).max()))
 maxerr=max(maxerr,float(np.max(np.abs(qq[0][:,0]-(pp[-1]*qq[-1]).sum(1)))))
 return r.pack(p,h),r.pack(Q,h),maxerr
def inspect(prep,preQ,postp,postQ,act,adv,u,h):
 hits=[];n_pos=0;rare_pos=0;all_desc=[];maxerr=0
 for j,a in enumerate(act):
  i=j//G
  if adv[j]<=0:continue
  idx=0;parent_p=1.;parent_Q=float(preQ[i,0])
  for d in range(1,h+1):
   idx=idx*K+int(a[d-1]);k=sum(K**v for v in range(d))+idx
   p=float(prep[i,k]);Q=float(preQ[i,k]);p2=float(postp[i,k]);Q2=float(postQ[i,k]);gain=Q-parent_Q;cond=p/parent_p
   if gain>=.1:
    n_pos+=1;rare=(cond<.1 or p<.01);rare_pos+=int(rare)
    rec=dict(update=u,rollout=j,root=i,depth=d,path=idx,node=k,adv=float(adv[j]),native_cond=cond,native_prefix=p,pre_Q=Q,post_Q=Q2,pre_m=p*Q,post_m=p2*Q2,post_prefix=p2,parent_preQ=parent_Q,root_pre_q=float(preQ[i,0]),root_post_q=float(postQ[i,0]),rare=rare)
    all_desc.append(rec)
    if rare and p2*Q2<p*Q and postQ[i,0]<preQ[i,0]:hits.append(rec)
   parent_p=p;parent_Q=Q
 return hits,all_desc,n_pos,rare_pos

def forward_loss(m,z,u,opt,return_grad=False):
 h,x,y,batch,act,unif,adv=data(z,u)
 a,lp,lpn=m.rollout(batch,h,1,uniforms=unif)
 assert torch.equal(a,act),(u,(a!=act).sum().item())
 reward=act[:,-1].eq(y.repeat_interleave(G)).float().reshape(B,G)
 assert np.array_equal(reward.numpy(),z['reward'][u]),u
 av2=(reward-reward.mean(1,keepdims=True))/(reward.std(1,unbiased=False,keepdims=True)+1e-8)
 assert torch.equal(av2.flatten(),adv),u
 err=float(np.nanmax(np.abs(lp.detach().numpy()-z['lp'][u,:,:h+1])))
 loss=-(adv*lp.sum(1)).mean();le=abs(float(loss.item())-float(z['loss'][u]))
 if return_grad:return (h,x,y,batch,act,adv,lp,loss)
 opt.zero_grad(set_to_none=True);loss.backward();opt.step()
 assert r.digest_model(m)==str(z['hash'][u]),(u,r.digest_model(m),z['hash'][u])
 return err,le

def witness(seed,out,z,hit):
 m,opt=make(seed,out)
 for u in range(hit['update']):forward_loss(m,z,u,opt)
 u=hit['update'];h,x,y,batch,act,adv,lp,loss=forward_loss(m,z,u,opt,True);j=hit['rollout'];i=hit['root'];d=hit['depth'];path=hit['path']
 P=[p for p in m.parameters() if p.requires_grad];names=[k for k,p in m.named_parameters() if p.requires_grad]
 p,Q,cond,mix=m.tree(x[i:i+1],y[i:i+1],h);diag=[p[d][0,path].log(),(p[d][0,path]*Q[d][0,path]).log(),Q[0][0,0]]
 dg=[torch.autograd.grad(v,P,retain_graph=True,allow_unused=True) for v in diag]
 weights=-adv[:,None].expand(-1,h+1)/(B*G);masks={}
 zero=torch.zeros_like(weights);one=zero.clone();one[j,d-1]=1;masks['selected_token']=one
 one=zero.clone();one[j,:]=1;one[j,d-1]=0;masks['rest_trajectory']=one
 one=zero.clone();one[i*G:(i+1)*G]=1;one[j]=0;masks['other_same_root']=one
 one=zero.clone()+1;one[i*G:(i+1)*G]=0;masks['other_roots']=one
 masks['full']=torch.ones_like(weights);masks['zero']=zero
 grads={k:torch.autograd.grad((weights*lp*v).sum(),P,retain_graph=True,allow_unused=True) for k,v in masks.items()}
 def arr(t,p):return torch.zeros_like(p) if t is None else t
 gg={k:[arr(t,p) for t,p in zip(gs,P)] for k,gs in grads.items()}
 sumerr=max(float((g-sum(gg[x][k] for x in ['selected_token','rest_trajectory','other_same_root','other_roots'])).abs().max()) for k,g in enumerate(gg['full']))
 def evalroot(mm):
  with torch.no_grad():p,Q,_,_=mm.tree(x[i:i+1],y[i:i+1],h)
  return [float(p[d][0,path]),float(Q[d][0,path]),float(p[d][0,path]*Q[d][0,path]),float(Q[0][0,0])]
 pre=evalroot(m);results={}
 for k,gs in gg.items():
  mm=copy.deepcopy(m);oo=torch.optim.Adam([mm.codes,*mm.route.parameters()],lr=.003);oo.load_state_dict(copy.deepcopy(opt.state_dict()))
  for pp,g in zip([p for p in mm.parameters() if p.requires_grad],gs):pp.grad=g.detach().clone()
  oo.step();post=evalroot(mm)
  results[k]=dict(direction=[float(sum((-g.double()*arr(t,pp).double()).sum() for g,t,pp in zip(gs,dd,P))) for dd in dg],post=post,post_prefix_ratio=post[0]/pre[0],post_mass_ratio=post[2]/pre[2])
  if k=='full':
   assert r.digest_model(mm)==str(z['hash'][u])
   final=mm
 # same computation relabelled, independent map and label verification
 rng=np.random.default_rng(32191);orig=x[i:i+1].numpy();rr=[];ys=[]
 for ii in range(8):
  perm=rng.permutation(r.C);xx=orig.copy();xx[:,:,:r.C]=0;xx[:,:,r.C:2*r.C]=0
  for k,v in enumerate(perm):
   xx[:,:,v]=orig[:,:,k];xx[:,:,r.C+v]=orig[:,:,r.C+k]
  rr.append(xx[0]);ys.append(perm[int(y[i])])
 rr=np.asarray(rr);ys=np.asarray(ys);assert np.array_equal(r.base.oracle(rr,h),ys)
 with torch.no_grad():before=m.tree(r.to(rr),r.to(ys),h)[1][0][:,0].tolist();after=final.tree(r.to(rr),r.to(ys),h)[1][0][:,0].tolist()
 return dict(hit=hit,name_order=names,pre=pre,component_sum_maxerr=sumerr,components=results,relabeled_root_q_before=before,relabeled_root_q_after=after)

def main():
 pa=argparse.ArgumentParser();pa.add_argument('--seed',type=int,required=True);pa.add_argument('--out',type=Path,required=True);a=pa.parse_args();r.configure();out=a.out;z=np.load(out/'warm.npz');m,opt=make(a.seed,out);all_hits=[];all_desc=[];counts=[];errors=[];trees={k:[] for k in ('pre_p','pre_Q','post_p','post_Q')};start=time.time()
 for u in range(len(z['h'])):
  h,x,y,batch,act,unif,adv=data(z,u);prep,preQ,e1=tree(m,x,y,h);e2,le=forward_loss(m,z,u,opt);postp,postQ,e3=tree(m,x,y,h)
  # Each sampled native conditional route logp matches its exact prefix tree parent/child ratio.
  idx=np.zeros(B*G,dtype=np.int64);parent=np.ones(B*G);root=np.arange(B*G)//G;ep=0.
  for d in range(1,h+1):
   idx=idx*K+act[:,d-1].numpy();k=sum(K**v for v in range(d))+idx;mass=prep[root,k];ep=max(ep,float(np.max(np.abs(np.log(mass/parent)-z['lp'][u,:,d-1]))));parent=mass
  errors.append([e1,e2,le,e3,ep]);hit,desc,n,rare=inspect(prep,preQ,postp,postQ,act.numpy(),adv.numpy(),u,h);all_hits.extend(hit);all_desc.extend(desc)
  spread=np.stack([(np.nanmax(preQ[:,sum(K**k for k in range(j+1)):sum(K**k for k in range(j+2))].reshape(B,K**j,K),axis=-1)-np.nanmin(preQ[:,sum(K**k for k in range(j+1)):sum(K**k for k in range(j+2))].reshape(B,K**j,K),axis=-1)).max(1) for j in range(h)],axis=1).max(1)
  counts.append(dict(update=u,h=h,true_q_positive=n,rare_true_q_positive=rare,rare_loss=len(hit),spread20=int((spread>=.2).sum()),mean_q=float(preQ[:,0].mean()),mean_q_delta=float((postQ[:,0]-preQ[:,0]).mean())))
  for k,v in zip(trees,[prep,preQ,postp,postQ]):trees[k].append(v)
  if (u+1)%150==0:print('replay',a.seed,u+1,'hits',len(all_hits),'positive',len(all_desc),'elapsed',round(time.time()-start,1),flush=True)
 assert r.digest_model(m)==torch.load(out/'warm.pt',weights_only=True)['model_hash']
 np.savez_compressed(out/'warm_exact_trees.npz',**{k:np.asarray(v) for k,v in trees.items()})
 # predeclared deterministic worst whole-root loss
 chosen=min(all_hits,key=lambda p:(p['root_post_q']-p['root_pre_q'],p['update'],p['root'],p['rollout'],p['depth'])) if all_hits else None
 wr=witness(a.seed,out,z,chosen) if chosen else None
 report=dict(seed=a.seed,updates=len(z['h']),model_hash_exact_all=True,max_errors=np.asarray(errors).max(0).tolist(),error_fields=['tree_pre_recurrence','saved_sample_logp','saved_loss','tree_post_recurrence','exact_prefix_cond_logp'],counts=counts,true_positive_q_occurrences=all_desc,rare_loss_witnesses=all_hits,witness=wr,elapsed=time.time()-start)
 (out/'replay.json').write_text(json.dumps(report,indent=2)+'\n')
 print('done',a.seed,len(all_desc),len(all_hits),report['max_errors'],flush=True)
if __name__=='__main__':main()
