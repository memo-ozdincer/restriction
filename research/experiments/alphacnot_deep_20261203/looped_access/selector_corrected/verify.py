import json, pathlib,numpy as np,torch
torch.set_num_threads(2)
p=pathlib.Path(__file__).parent;bank=np.load(p.parent/'artifacts/ck1600_audit.npz');states=bank['states'];hold=bank['holdout'];lookup=bank['T'];N=len(states);A=np.array([(i,j) for i in range(4) for j in range(4) if i!=j]);L=np.array([1,2,4,8,16]);count=solved=flat_nonzero=flat_groups=0; max_adv_diff=0.
for f in sorted(p.glob('raw_*.npz')):
 a=np.load(f);s=states[a['roots']];length=np.zeros(s.shape,int);remaining=np.full(s.shape,24);done=s==273 # immediately reset to identity below
 I=sum(1<<(5*i) for i in range(4));done=s==I
 assert not np.isin(s,hold).any()
 for t in range(12):
  v=a['valid'][:,t];idx=a['a'][:,t];ll=L[a['l'][:,t]]
  assert np.array_equal(s,states[a['s'][:,t]])
  assert np.array_equal(remaining,a['b'][:,t])
  assert np.array_equal(v,(~done)&(remaining>0))
  assert (remaining[v]>=ll[v]).all()
  i,j=A[idx,0],A[idx,1];ns=s^(((s>>(4*i))&15)<<(4*j))
  s=np.where(v,ns,s);remaining-=ll*v;length+=v;done|=s==I
 q=np.where(done,(13-length)/12,0.)
 assert np.max(abs(q-a['reward']))<1e-7
 r=torch.tensor(a['reward']).reshape(-1,8);adv=torch.where(r.max(1,keepdim=True).values==r.min(1,keepdim=True).values,0.,(r-r.mean(1,keepdim=True))/(r.std(1,unbiased=False,keepdim=True)+1e-6)).reshape(q.shape).numpy()
 diff=float(np.max(abs(adv-a['adv'])));max_adv_diff=max(max_adv_diff,diff)
 assert diff<1e-6
 same=(r.max(1).values==r.min(1).values).numpy();flat_groups+=int(same.sum());flat_nonzero+=int((same & (abs(adv.reshape(-1,8)).max(1)>1e-6)).sum())
 count+=s.size;solved+=done.sum()
print(json.dumps({'proposals':count,'solved':int(solved),'all_train_transitions_valid':True,'budget_valid':True,'reward_adv_verified':True,'max_adv_diff':max_adv_diff,'identical_reward_groups':flat_groups,'identical_reward_groups_with_fp_residual_adv':flat_nonzero},indent=2))
