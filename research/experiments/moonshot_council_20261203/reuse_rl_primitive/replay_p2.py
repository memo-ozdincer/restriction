"""Exact second replay: p2-only from pristine init, paired roots/uniforms and all rewards."""
import json,hashlib,torch,numpy as np
from pathlib import Path
import run as r
old=r.r;HERE=Path(__file__).resolve().parent;out=HERE/'p2-only-42'
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
report=json.loads((out/'report.json').read_text());z=np.load(out/'trace.npz');trace=z['trace'];torch.manual_seed(42);m=old.Model('static-key');assert old.sh(m)==report['init_sha'];opt=torch.optim.AdamW(m.parameters(),lr=.001);rng=np.random.default_rng(770142);ar=np.random.default_rng(770242);ex=r.exclude();h=hashlib.sha256();uh=hashlib.sha256();allh=hashlib.sha256();ah=hashlib.sha256();rh=hashlib.sha256();step=0;mix=0;succ=0
for u in range(3000):
 n=int(rng.choice((4,)));p=int(rng.choice((1,2)));ids,f,y=old.gen(rng,r.B,n,p);hs=old.digest(ids,f,p)
 while set(hs)&ex:ids,f,y=old.gen(rng,r.B,n,p);hs=old.digest(ids,f,p)
 allh.update(b''.join(hs));un=ar.random((r.B,r.G,n),dtype=np.float32)
 if p==1:continue
 h.update(b''.join(hs));uh.update(un.tobytes());x=torch.from_numpy(old.xbits(ids,f));yy=torch.from_numpy(y);lg=m(x,1);loss,act,reward,adv=r.rl_loss(lg,yy,torch.from_numpy(un),check=step==0)
 ac=act.numpy().astype(np.uint8);re=reward.numpy().astype(np.uint8);ah.update(ac.tobytes());rh.update(re.tobytes());ms=int(((reward.sum(1)>0)&(reward.sum(1)<r.G)).sum());sc=int(reward.sum());mix+=ms;succ+=sc
 assert trace[step,0]==u and trace[step,1]==float(loss.detach()) and trace[step,3]==ms and trace[step,4]==sc
 key=f'u{u}'
 if key+'_ids'in z.files:
  for k,v in [('ids',ids),('f',f),('y',y),('actions',ac),('reward',re),('adv',adv.numpy()),('logits',lg.detach().numpy()),('uniform',un)]:assert np.array_equal(v,z[key+'_'+k]),(u,k)
 opt.zero_grad(set_to_none=True);loss.backward();opt.step();step+=1
assert step==report['p2_updates'] and mix==report['mixed'] and succ==report['successes'] and h.hexdigest()==report['p2_data_sha'] and uh.hexdigest()==report['p2_uniform_sha'] and allh.hexdigest()==report['full_original_stream_sha'] and ah.hexdigest()==report['action_sha'] and rh.hexdigest()==report['reward_sha'] and old.sh(m)==report['model_sha']
(out/'exact_replay.json').write_text(json.dumps(dict(all_updates_replayed=step,exact_loss_match=True,full_digests_match=True,all_raw_match=True,model_sha=old.sh(m),success=succ,mixed=mix),indent=2)+'\n')
print('all exact',step,old.sh(m))
