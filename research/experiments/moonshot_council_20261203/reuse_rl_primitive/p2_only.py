import json,hashlib,torch,numpy as np,time
from pathlib import Path
import run as r
old=r.r;HERE=Path(__file__).resolve().parent
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
seed=42;torch.manual_seed(seed);m=old.Model('static-key');init=old.sh(m);opt=torch.optim.AdamW(m.parameters(),lr=.001);rng=np.random.default_rng(770100+seed);ar=np.random.default_rng(770200+seed);ex=r.exclude();hh=hashlib.sha256();uh=hashlib.sha256();allh=hashlib.sha256();ah=hashlib.sha256();rh=hashlib.sha256();rows=[];raw={};mixed=succ=0;out=HERE/'p2-only-42';out.mkdir(exist_ok=True);start=time.time()
# Validate paired original p2 stream using archived raw recorded every100 updates.
orig=np.load(HERE/'sampled_rl-42/train_trace.npz');trace=orig['trace']
for u in range(3000):
 n=int(rng.choice((4,)));p=int(rng.choice((1,2)));ids,f,y=old.gen(rng,r.B,n,p);hs=old.digest(ids,f,p)
 while set(hs)&ex:ids,f,y=old.gen(rng,r.B,n,p);hs=old.digest(ids,f,p)
 allh.update(b''.join(hs));un=ar.random((r.B,r.G,n),dtype=np.float32);assert p==int(trace[u,7]);key=f's1_u{u}'
 if key+'_ids'in orig.files:
  for k,v in [('ids',ids),('f',f),('y',y),('uniform',un)]:assert np.array_equal(v,orig[key+'_'+k])
 if p==1:continue
 hh.update(b''.join(hs));uh.update(un.tobytes());x=torch.from_numpy(old.xbits(ids,f));yy=torch.from_numpy(y);logits=m(x,1)
 expected=logits.detach().log_softmax(-1).gather(-1,yy[...,None]).squeeze(-1).sum(-1).exp().numpy()
 loss,acts,reward,adv=r.rl_loss(logits,yy,torch.from_numpy(un),check=len(rows)==0);re=reward.numpy().astype(np.uint8);ac=acts.numpy().astype(np.uint8);ah.update(ac.tobytes());rh.update(re.tobytes());ms=int(((reward.sum(1)>0)&(reward.sum(1)<r.G)).sum());sc=int(reward.sum());mixed+=ms;succ+=sc
 if len(rows)%100==0 or len(rows)==1472:
  k=f'u{u}'
  for q,v in [('ids',ids),('f',f),('y',y),('actions',ac),('reward',re),('adv',adv.numpy()),('logits',logits.detach().numpy()),('uniform',un)]:raw[k+'_'+q]=v
 opt.zero_grad(set_to_none=True);loss.backward();opt.step();rows.append([u,float(loss.detach()),float(expected.mean()),ms,sc])
 if len(rows)%250==0:print('p2-only',len(rows),'q',round(np.mean([a[2] for a in rows[-100:]]),5),'mixed',mixed,'success',succ,'s',round(time.time()-start,1),flush=True)
assert len(rows)==1473;assert allh.hexdigest()==json.loads((HERE/'sampled_rl-42/report.json').read_text())['stages'][0]['train_sha']
m.eval();_,ev,bankraw=r.qualify_eval(m,4,.9,.6,.5);gate=ev['4-2-cycle']['whole']>=.6*128 and ev['4-2-random']['whole']>=.6*128 and ev['cf']['both']>=.5*ev['cf']['n']
np.savez_compressed(out/'trace.npz',trace=np.asarray(rows),**raw);np.savez_compressed(out/'eval.npz',**bankraw);torch.save({'model':m.state_dict(),'model_hash':old.sh(m)},out/'final.pt')
res=dict(seed=seed,init_sha=init,p2_updates=len(rows),p2_roots=len(rows)*r.B,p2_proposals=len(rows)*r.B*r.G,p2_data_sha=hh.hexdigest(),p2_uniform_sha=uh.hexdigest(),full_original_stream_sha=allh.hexdigest(),action_sha=ah.hexdigest(),reward_sha=rh.hexdigest(),mixed=mixed,successes=succ,block_node_ticks=len(rows)*r.B*4,attention_pair_ticks=len(rows)*r.B*16,model_sha=old.sh(m),native=ev,p2_gate=gate,runtime_s=time.time()-start)
# No training extension. If native p2 qualifies, test heldout p2 and own-output reuse from original input.
if gate:
 sv={};arrays={}
 with torch.no_grad():
  for n in (6,8,16,64):
   for kind in ('cycle','random'):
    ids,f,y=old.bank(n,2,kind,128,681110+100*n+1000*(kind=='random'));a=old.pred(m,ids,f,2,torch.device('cpu'));key=f'{n}-2-{kind}';sv[key]=r.met(a,y)
    for k,v in [('ids',ids),('f',f),('y',y),('a',a)]:arrays[key+'_'+k]=v
  for p in (4,8,16,32):
   n=64;ids,f,y=old.bank(n,p,'cycle',128,681913+p);a=old.pred(m,ids,f,p,torch.device('cpu'));g=f.copy()
   for _ in range(int(np.log2(p))):g=old.pred(m,ids,g,2,torch.device('cpu'))
   sv[f'{n}-{p}-cycle']=dict(native=r.met(a,y),own_refresh_from_input=r.met(g,y))
   for k,v in [('ids',ids),('f',f),('y',y),('a',a),('g',g)]:arrays[f'{n}-{p}-cycle_'+k]=v
 res['scale']=sv;np.savez_compressed(out/'scale.npz',**arrays)
(out/'report.json').write_text(json.dumps(res,indent=2)+'\n');print(res,flush=True)
