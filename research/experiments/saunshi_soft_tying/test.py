import copy, numpy as np, torch
import run,base
from torch.nn import functional as F
torch.set_num_threads(1);torch.set_num_interop_threads(1)
m,opt,dr,ar,pr,rec=run.load(42,'hard');m2,opt2,dr2,ar2,pr2,rec2=run.load(42,'hard')
c=base.counters();c2=base.counters();c2.update(reg_pairs=0,reg_element_pairs=0)
for i in range(10):
 h=int(dr.integers(1,5));assert h==int(dr2.integers(1,5));base.update(m,opt,'ce',h,dr,ar,pr,c);run.update(m2,opt2,'ce',h,dr2,ar2,pr2,c2,None)
 assert base.digest(m,opt)==base.digest(m2,opt2),i
assert all(base.seal(c2)[k]==v for k,v in base.seal(c).items())
n,no,*_=run.load(42,'free');assert abs(float(run.penalty(n).detach()))<1e-6
with torch.no_grad(): n.blocks[1].q.weight[0,0]+=.1
ls=run.penalty(n);assert float(ls.detach())>0;ls.backward();assert n.blocks[1].q.weight.grad.abs().sum()>0
print('PASS initial clone/Adam, equal logits, original hard CE step equality, cosine penalty gradient')
