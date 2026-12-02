import torch,numpy as np
from run import *
torch.set_num_threads(1);torch.manual_seed(81);np.random.seed(81)
m=model();xs,ns,y,z=generate_prompt_matrix_parity(4,max_len=5,max_num_digits=4);verify(xs,ns,y,z)
x=torch.tensor(convert_to_one_hot(xs));old=m.looped_forward(x,6);new=noisy_forward(m,x,6,None);zero=noisy_forward(m,x,6,torch.zeros(5,*x.shape[:2],WIDTH))
assert all(torch.equal(a,b) and torch.equal(a,c) for a,b,c in zip(old,new,zero))
out=noisy_forward(m,x,6,.3*torch.randn(5,*x.shape[:2],WIDTH));o=torch.stack([out[ns[t].item()-1][t] for t in range(len(x))]);F.cross_entropy(o[z==1],y[z==1]).backward()
assert m._read_in.weight.grad is not None and m._backbone.h[0].attn.c_attn.weight.grad is not None
print('official parity generator verified; zero-noise wrapper bit-identical and noisy BPTT successful')
