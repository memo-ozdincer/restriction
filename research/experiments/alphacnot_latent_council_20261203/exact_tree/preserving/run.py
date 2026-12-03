import argparse,copy,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
import torch
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('treebase',HERE.parent/'run.py')
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
B,G,C,K=r.B,r.G,r.C,r.K;WARM=600
def preserve_check(m):
 checks=[]
 with torch.no_grad():
  for h in range(1,5):
   x,y=r.bank(982230+h,8,h,128);x=r.to(x);y=r.to(y)
   logits=m.core(x,h);p0=logits.softmax(-1)
   p,Q,c,mix=m.tree(x[:16],y[:16],h)
   err=float((mix-p0[:16]).abs().max())
   forced=[]
   for code in range(K):
    q,rows=m.encode(x)
    for _ in range(h):q=m.step(q,rows,torch.full((len(x),),code,dtype=torch.long))
    forced.append(float((m.out(q)-logits).abs().max()))
   spread=float((Q[-1]-Q[-1][:,:1]).abs().max())
   assert max(forced)==0 and err<1e-5 and spread<1e-5,(h,forced,err,spread)
   checks.append(dict(h=h,constant_code_logits_maxerr=forced,tree_mix_maxerr=err,leaf_Q_spread=spread))
 return checks
def suffix_roots(seed):
 dr=np.random.default_rng(32200+seed);seen=r.exclusions();roots=set()
 for update in range(r.UPDATES):
  h=int(dr.integers(1,5));x,y=r.bank(int(dr.integers(1,2**31)),8,h,B)
  while set(r.ids(x,h))&seen or len(set(r.ids(x,h)))!=B:x,y=r.bank(int(dr.integers(1,2**31)),8,h,B)
  new=set(r.ids(x,h));seen.update(new);roots.update(new)
 return roots
def warm(m,seed,out):
 for p in m.core.parameters():p.requires_grad_(False)
 opt=torch.optim.Adam([m.codes,*m.route.parameters()],lr=.003)
 dr=np.random.default_rng(748100+seed);ar=np.random.default_rng(748300+seed);reserved=r.exclusions()|suffix_roots(seed);seen=set(reserved);recs=[];start=time.time()
 for update in range(WARM):
  h=int(dr.integers(1,5));x,y=r.bank(int(dr.integers(1,2**31)),8,h,B)
  while set(r.ids(x,h))&seen or len(set(r.ids(x,h)))!=B:x,y=r.bank(int(dr.integers(1,2**31)),8,h,B)
  seen.update(r.ids(x,h));xx=r.to(x).repeat_interleave(G,0);yy=r.to(y).repeat_interleave(G);u=ar.random((B*G,h+1),dtype=np.float32)
  actions,lp,lp1=m.rollout(xx,h,1,uniforms=r.to(u));reward=actions[:,-1].eq(yy).float().reshape(B,G);adv=(reward-reward.mean(1,keepdims=True))/(reward.std(1,unbiased=False,keepdims=True)+1e-8)
  loss=-(adv.flatten()*lp.sum(1)).mean();opt.zero_grad(set_to_none=True);loss.backward();opt.step()
  pad=lambda a,f:np.pad(a.detach().numpy(),((0,0),(0,5-a.shape[1])),constant_values=f)
  recs.append(dict(h=h,x=x,y=y,actions=pad(actions,-1),lp=pad(lp,np.nan),reward=reward.numpy(),adv=adv.numpy(),loss=np.float32(loss.item()),hash=r.digest_model(m),u=np.pad(u,((0,0),(0,5-u.shape[1])),constant_values=np.nan)))
  if (update+1)%150==0:print('warm',seed,update+1,'R',reward.mean().item(),'code RMS',m.codes.detach().square().mean().sqrt().item(),'elapsed',round(time.time()-start,1),flush=True)
 np.savez_compressed(out/'warm.npz',**{k:np.asarray([z[k] for z in recs]) for k in recs[0]});torch.save({'model':m.state_dict(),'opt':opt.state_dict(),'model_hash':r.digest_model(m)},out/'warm.pt')
 for p in m.core.parameters():p.requires_grad_(True)
 return dict(steps=WARM,proposals=WARM*B*G,logical_core_calls=int(sum(z['h'] for z in recs)*B*G),mixed_groups=int(sum(np.count_nonzero((z['reward'].sum(1)>0)&(z['reward'].sum(1)<G)) for z in recs)),successful=int(sum(z['reward'].sum() for z in recs)),duration=time.time()-start,final_code_rms=float(m.codes.detach().square().mean().sqrt()),final_code_pairdist=torch.pdist(m.codes.detach()).tolist(),exact_model_hash=r.digest_model(m),reserved_roots=len(reserved),warm_roots=len(seen)-len(reserved))
def main():
 pa=argparse.ArgumentParser();pa.add_argument('--seed',type=int,required=True);pa.add_argument('--out',type=Path,required=True);a=pa.parse_args();r.configure();torch.manual_seed(a.seed);out=a.out;out.mkdir(parents=True,exist_ok=True)
 m=r.Model(a.seed)
 with torch.no_grad():m.codes.zero_()
 initial_core={k:v.detach().clone() for k,v in m.core.state_dict().items()}
 checks=preserve_check(m);torch.save({'model':m.state_dict(),'model_hash':r.digest_model(m)},out/'zero_initial.pt')
 init_q=r.evaluate(m,True);(out/'init_qualification.json').write_text(json.dumps(init_q,indent=2)+'\n')
 w=warm(m,a.seed,out)
 assert all(torch.equal(v,m.core.state_dict()[k]) for k,v in initial_core.items())
 q=r.evaluate(m,True);p=q['8-1-False'];f=q['8-4-False'];c=q['cf'];qualified=p['greedy']/p['n']>=.85 and f['greedy']/f['n']>=.7 and c['both']/c['n']>=.6 and f['branch_spread20']/f['n']>=.05
 qr=dict(seed=a.seed,qualified=qualified,preservation=checks,qualification=q,warmup=w,base_source_sha=r.sha(r.BASE/f'results/prefix-static-{a.seed}-ce.pt'));(out/'qualification.json').write_text(json.dumps(qr,indent=2)+'\n')
 print('qual-preserving',a.seed,qualified,'hop1',p['greedy'],'hop4',f['greedy'],'cf',c['both'],c['n'],'spread',f['branch_spread20'],flush=True)
 if qualified:
  (out/'frozen_eval.json').write_text(json.dumps(r.evaluate(m),indent=2)+'\n')
  for temp in (1,2):
   od=out/f'T{temp}';od.mkdir(exist_ok=True);r.train(copy.deepcopy(m),a.seed,temp,od)
if __name__=='__main__':main()
