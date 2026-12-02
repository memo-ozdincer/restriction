import numpy as np, torch
import run
torch.set_num_threads(1)
for long in (False,True):
 x,f,s=run.tables(np.random.default_rng(7),64,8,long)
 for h in (1,4,17,31):assert np.array_equal(run.target(f,s,h),run.oracle(x,h))
 for i in range(len(x)):
  assert len(set(f[i][f[i]>=0]))==8
 if long:assert np.array_equal(run.target(f,s,8),s)
 for arch in ('static','global'):
  m=run.Model(arch)
  inp=torch.from_numpy(x)
  z=m(inp,4);assert z.shape==(64,16)
  perm=inp.clone();perm[:,1:]=perm[:,1:].flip(1)
  assert torch.max(torch.abs(z-m(perm,4))).item()<1e-4
  z.sum().backward();assert all(p.grad is not None for p in m.parameters())
  dyn=1 if arch=='static' else 9
  assert torch.equal(z,m(inp,4,torch.zeros(4,64,dyn,32)))
  assert m(inp,4,trajectory=True).shape==(64,4,16)
  cf=run.cf(m);assert cf['N']>0 and cf['both']<=cf['N']
  assert cf['permutation_max_difference']<1e-3
print('all tests passed')
