import json,hashlib,time,torch,numpy as np,copy
from pathlib import Path
import run as r
old=r.r;HERE=Path(__file__).resolve().parent
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
@torch.no_grad()
def q(m,x,y,T):return m(x,T).log_softmax(-1).gather(-1,y[...,None]).squeeze(-1).sum(-1).exp().numpy()
def audit(seed):
 folder=HERE/f'sampled_rl-{seed}';report=json.loads((folder/'report.json').read_text())['stages'][0];z=np.load(folder/'train_trace.npz');tr=z['trace'];torch.manual_seed(seed);m=old.Model('static-key');opt=torch.optim.AdamW(m.parameters(),lr=.001)
 rng=np.random.default_rng(770100+seed);ar=np.random.default_rng(770200+seed);ex=r.exclude();h=hashlib.sha256();ah=hashlib.sha256();rh=hashlib.sha256();data=[];witnesses=[];raw=[];maxloss=0
 zz,cf=r.gate_banks(4);ids=np.concatenate((zz['4-2-cycle'][0][:16],zz['4-2-random'][0][:16]));f=np.concatenate((zz['4-2-cycle'][1][:16],zz['4-2-random'][1][:16]));yy=np.concatenate((zz['4-2-cycle'][2][:16],zz['4-2-random'][2][:16]))
 fixedx=torch.from_numpy(old.xbits(ids,f));fixedy=torch.from_numpy(yy)
 for u in range(3000):
  n=int(rng.choice((4,)));p=int(rng.choice((1,2)));ids,f,y=old.gen(rng,r.B,n,p);hs=old.digest(ids,f,p)
  while set(hs)&ex:ids,f,y=old.gen(rng,r.B,n,p);hs=old.digest(ids,f,p)
  h.update(b''.join(hs));x=torch.from_numpy(old.xbits(ids,f));lab=torch.from_numpy(y);T=int(np.log2(p));logits=m(x,T)
  pre=logits.detach().log_softmax(-1).gather(-1,lab[...,None]).squeeze(-1).sum(-1).exp().numpy();fixedpre=q(m,fixedx,fixedy,1)
  uniforms=torch.from_numpy(ar.random((r.B,r.G,n),dtype=np.float32))
  loss,acts,reward,adv=r.rl_loss(logits,lab,uniforms,check=u==0);act=acts.numpy().astype(np.uint8);rew=reward.numpy().astype(np.uint8);ah.update(act.tobytes());rh.update(rew.tobytes())
  key=f's1_u{u}'
  if key+'_actions' in z.files:
   for k,v in [('ids',ids),('f',f),('y',y),('actions',act),('reward',rew),('adv',adv.numpy()),('logits',logits.detach().numpy()),('uniform',uniforms.numpy())]:assert np.array_equal(v,z[key+'_'+k]),(u,k)
  maxloss=max(maxloss,abs(float(loss.detach())-float(tr[u,1])))
  assert int(reward.sum())==int(tr[u,5]) and int(((reward.sum(1)>0)&(reward.sum(1)<r.G)).sum())==int(tr[u,4])
  opt.zero_grad(set_to_none=True);loss.backward();opt.step();post=q(m,x,lab,T);fixedpost=q(m,fixedx,fixedy,1)
  counts=rew.sum(1);mix=(counts>0)&(counts<r.G);dec=(post<pre)&mix;inc=(post>pre)&mix;data.append(dict(u=u,p=p,successful=int(counts.sum()),mixed=int(mix.sum()),mean_q_before=float(pre.mean()),mean_q_after=float(post.mean()),positive_groups_decreased=int(dec.sum()),positive_groups_increased=int(inc.sum()),fixed_p2_q_before=float(fixedpre.mean()),fixed_p2_q_after=float(fixedpost.mean())))
  raw.append(dict(p=p,pre=pre,post=post,counts=counts,fixedpre=fixedpre,fixedpost=fixedpost))
  if p==2 and mix.any():
   # Among genuinely rewarded groups, highest positive group-credit q before update and q decline.
   for i in np.flatnonzero(dec):
    rec=dict(update=u,root=int(i),pre_q=float(pre[i]),post_q=float(post[i]),successes=int(counts[i]),fixed_p2_q_after=float(fixedpost.mean()),ids=ids[i].tolist(),f=f[i].tolist(),y=y[i].tolist(),actual_successful_map=act[i,np.flatnonzero(rew[i])[0]].tolist())
    witnesses.append(rec)
 assert maxloss==0 and h.hexdigest()==report['train_sha'] and ah.hexdigest()==report['action_sha'] and rh.hexdigest()==report['reward_sha'] and old.sh(m)==report['model_sha']
 summary={}
 for p in (1,2):
  rows=[v for v in data if v['p']==p];summary[str(p)]=dict(updates=len(rows),proposals=len(rows)*r.B*r.G,success=sum(a['successful'] for a in rows),mixed=sum(a['mixed'] for a in rows),decreased=sum(a['positive_groups_decreased'] for a in rows),increased=sum(a['positive_groups_increased'] for a in rows),
  quarters=[dict(updates=len(s),success=sum(a['successful'] for a in s),mixed=sum(a['mixed'] for a in s),mean_q=float(np.mean([a['mean_q_before'] for a in s])) if s else None) for k in range(4) if (s:=[a for a in rows if k*750<=a['u']<(k+1)*750])])
 np.savez_compressed(folder/'replay_raw.npz',**{k:np.asarray([a[k] for a in raw]) for k in raw[0]})
 out=dict(seed=seed,full_digest_replay=True,max_loss_error=maxloss,summary=summary,rows=data,p2_witnesses=witnesses,selected_witness=max(witnesses,key=lambda a:a['pre_q']) if witnesses else None)
 (folder/'replay.json').write_text(json.dumps(out,indent=2)+'\n')
 print(seed,summary,'selected',out['selected_witness'],flush=True)
for s in (42,43):audit(s)
