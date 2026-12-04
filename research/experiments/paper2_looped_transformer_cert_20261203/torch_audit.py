"""Independent implementation audit: compare archived training forward with
PyTorch's actual masked scaled_dot_product_attention and Arb exact-real
singleton replay at 12 ticks. No training."""
import sys,json,itertools
from pathlib import Path
import torch
from torch.nn import functional as F
import train
P=Path(__file__).parent
m=train.Model(8).double()
d=json.loads((P/'model-8.json').read_bytes());m.load_state_dict({k:torch.tensor(v,dtype=torch.float64) for k,v in d['weights'].items()})
b=torch.tensor(list(itertools.product([0.,1.],repeat=2)),dtype=torch.float64)
with torch.no_grad():
    z,trace=m(b,12,True)
    x=m.enc(m.inputs(b));h=x;blk=m.block
    B,N,H=h.shape
    pos=torch.arange(N); delta=pos[:,None]-pos[None,:]
    mask=(delta>=0)&(delta<=1)
    for t in range(12):
        h=h+x
        q,k,v=blk.qkv(h).reshape(B,N,3,H).unbind(2)
        att=F.scaled_dot_product_attention(q[:,None],k[:,None],v[:,None],attn_mask=mask,dropout_p=0.)[:,0]
        h=blk.norm1(h+blk.proj(att));h=blk.norm2(h+blk.ff2(F.relu(blk.ff1(h))))
    z2=m.out(h).squeeze(-1)
a=json.loads((P/'singleton_audit.json').read_bytes())
z3=torch.tensor(a,dtype=torch.float64)
result={'n':len(b),'torch_training_vs_standard_SDPA_max_hidden_delta':float((h-trace[-1]).abs().max()),
        'torch_training_vs_standard_SDPA_max_logit_delta':float((z-z2).abs().max()),
        'torch_training_vs_Arb_singleton_midpoint_max_logit_delta':float((z-z3).abs().max()),
        'torch_training_logits':z.tolist(),'torch_SDPA_logits':z2.tolist(),'Arb_midpoint_logits':a}
print(result)
assert result['torch_training_vs_standard_SDPA_max_logit_delta']<1e-10
assert result['torch_training_vs_Arb_singleton_midpoint_max_logit_delta']<1e-10
(P/'torch_audit.json').write_text(json.dumps(result,indent=2))
