import json,itertools,torch,math,numpy as np
from torch.nn import functional as F
from pathlib import Path
import run as r
HERE=Path(__file__).resolve().parent
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
@torch.no_grad()
def mix(m,hq,hv,hr,keys):
 d=m.block.d;b,n,_=hq.shape
 def s(x):return x.reshape(b,n,r.HEADS,d//r.HEADS).transpose(1,2)
 q=m.block.q(m.block.n1(hq));k=m.block.k(m.block.nk(keys));v=m.block.v(m.block.n1(hv))
 out=F.scaled_dot_product_attention(s(q),s(k),s(v)).transpose(1,2).reshape(b,n,d)
 h=hr+m.block.o(out);return h+m.block.ff(m.block.n2(h))
@torch.no_grad()
def check(m):
 ids,f,y=r.bank(64,16,'cycle',128,991000+6400+16)
 x=torch.from_numpy(r.xbits(ids,f));hN=m.e(x);keys=m.key(x[...,:r.K])
 for _ in range(3):hN=m.block(hN,keys)
 pr=m.logits(hN,keys).argmax(-1).numpy();truthprev=r.powseq(f,8);goodprev=(pr==truthprev).all(1);xF=torch.from_numpy(r.xbits(ids,pr));hF=m.e(xF)
 hh={'N':hN,'F':hF};results={};raw={}
 for q,v,res in itertools.product('NF',repeat=3):
  logits=m.logits(mix(m,hh[q],hh[v],hh[res],keys),keys);out=logits.argmax(-1).numpy();g=out==y;name=q+v+res
  if name in ('NNN','FFF'):
   base=m.logits(m.block(hh[q],keys),keys);assert torch.equal(base,logits) or torch.allclose(base,logits,atol=1e-5,rtol=1e-5)
   assert torch.equal(base.argmax(-1),logits.argmax(-1))
  results[name]=dict(whole=int(g.all(1).sum()),nodes=int(g.sum()),previous_whole_correct=int(goodprev.sum()),previous_whole_correct_now_correct=int(g.all(1)[goodprev].sum()),selected_nodes=int(g[goodprev].sum()),selected_total=int(g[goodprev].size))
  raw[name]=out
 return results,dict(ids=ids,f=f,truth=y,prev=pr,prev_truth=truthprev,**raw)
out={};raw={}
for name in ('static-key-42','static-key-43'):
 m=r.Model('static-key');m.load_state_dict(torch.load(HERE/name/'final.pt',weights_only=True)['model']);m.eval();out[name],z=check(m)
 for k,v in z.items():raw[name+'_'+k]=v
(HERE/'cross_use.json').write_text(json.dumps(out,indent=2)+'\n');np.savez_compressed(HERE/'cross_use_raw.npz',**raw)
print(json.dumps(out,indent=2))
