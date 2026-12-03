"""Independent direct forced-route vs vectorized tree and archive integrity check."""
import importlib.util,itertools,json
from pathlib import Path
import numpy as np
import torch
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('treebase',HERE.parent/'run.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
r.configure();res={}
for s in (42,43,44):
 folder=HERE/f'pilot-{s}';z=np.load(folder/'warm.npz');trees=np.load(folder/'warm_exact_trees.npz')
 # Exact identity overlap and label verification.
 ids=[];correct=0
 for u,h in enumerate(z['h']):
  h=int(h);x=z['x'][u];y=z['y'][u];assert np.array_equal(r.base.oracle(x,h),y)
  ids.extend(r.ids(x,h));actual=(z['actions'][u,:,h]==np.repeat(y,r.G)).reshape(r.B,r.G)
  assert np.array_equal(actual,z['reward'][u]);correct+=int(actual.sum())
 assert len(set(ids))==len(ids)==9600 and not (set(ids)&r.exclusions())
 errs=[]
 for fname in ('zero_initial.pt','warm.pt'):
  m=r.Model(s);m.load_state_dict(torch.load(folder/fname,weights_only=True)['model']);m.eval()
  for h in range(1,5):
   x,y=r.bank(310009+h,8,h,4);p,Q,_,mix=m.tree(r.to(x),r.to(y),h)
   path=np.asarray(list(itertools.product(range(r.K),repeat=h)),dtype=np.int64)
   forced=np.concatenate((np.tile(path,(4,1)),np.repeat(y,len(path))[:,None]),1)
   with torch.no_grad():_,lp,lpn=m.rollout(r.to(x).repeat_interleave(len(path),0),h,1,forced=r.to(forced))
   p_direct=lpn[:,:h].sum(1).exp().reshape(4,-1).numpy()
   q_direct=lpn[:,h].exp().reshape(4,-1).numpy()
   qmix=(p_direct.astype(np.float64)*q_direct.astype(np.float64)).sum(1)
   err=[float(np.max(np.abs(a-b))) for a,b in [(p_direct,p[-1].detach().numpy()),(q_direct,Q[-1].detach().numpy()),(qmix,Q[0].detach().numpy()[:,0])]]
   assert max(err)<2e-5,(s,fname,h,err)
   errs.append(dict(phase=fname,h=h,leaf_probability_max_error=err[0],leaf_Q_max_error=err[1],total_q_max_error=err[2]))
 res[str(s)]=dict(all_labels_verified=9600,all_rollout_rewards_verified=int(correct),unique_identity_count=len(ids),tree_direct_forced_checks=errs)
(HERE/'independent.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps(res))
