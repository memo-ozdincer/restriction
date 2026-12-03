"""Posthoc retrieval alignment vs native decoded values, no oracle fed to model."""
import json,torch,math,numpy as np
from pathlib import Path
import run as r
HERE=Path(__file__).resolve().parent
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
@torch.no_grad()
def check(m,n,p):
 ids,f,y=r.bank(n,p,'cycle',128,991000+100*n+p)
 x=torch.from_numpy(r.xbits(ids,f));h=m.e(x);keys=m.key(x[...,:r.K]);truth=f.copy();res=[];previous_pred=m.logits(h,keys).argmax(-1).numpy()
 for t in range(int(np.log2(p))):
  d=m.block.d;a=m.block.n1(h);ks=m.block.nk(keys if m.arch=='static-key' else h+keys)
  qq=m.block.q(a).reshape(len(h),n,r.HEADS,d//r.HEADS).transpose(1,2)
  kk=m.block.k(ks).reshape(len(h),n,r.HEADS,d//r.HEADS).transpose(1,2)
  att=(qq@kk.transpose(-1,-2))/math.sqrt(d//r.HEADS);pp=att.softmax(-1).numpy();target=truth[:,None,:,None].repeat(r.HEADS,axis=1)
  mass=np.take_along_axis(pp,target,axis=-1)[...,0];top=pp.argmax(-1)==target[...,0]
  logits=m.logits(h,keys);sorted_logits=logits.topk(2,-1).values;readout_margin=(sorted_logits[...,0]-sorted_logits[...,1]).numpy()
  prevcorrect=previous_pred==truth;both=prevcorrect&np.take_along_axis(prevcorrect,truth,axis=1)
  h=m.block(h,keys if m.arch=='static-key' else h+keys);pred=m.logits(h,keys).argmax(-1).numpy();truth2=np.take_along_axis(truth,truth,axis=1);wrong=pred!=truth2;bad=wrong&both;good=~wrong&both
  def mm(a,mask):return None if not mask.any() else np.asarray(a)[mask].mean().item()
  res.append(dict(t=t+1,prev_power=2**t,next_power=2**(t+1),correct_prev=int(prevcorrect.sum()),both_prev=int(both.sum()),wrong=int(wrong.sum()),wrong_both_prev=int(bad.sum()),good_both_prev=int(good.sum()),
  head_top_target_count=top.sum((0,2)).tolist(),head_mass_mean=mass.mean((0,2)).tolist(),besthead_mass_bad=mm(mass.max(1),bad),besthead_mass_good=mm(mass.max(1),good),any_head_top_bad=mm(top.any(1),bad),any_head_top_good=mm(top.any(1),good),prior_readout_margin_bad=mm(readout_margin,bad),prior_readout_margin_good=mm(readout_margin,good)))
  truth=truth2;previous_pred=pred
 return res
out={}
for name in ('static-key-42','static-key-43','dynamic-key-42'):
 m=r.Model(name.rsplit('-',1)[0]);m.load_state_dict(torch.load(HERE/name/'final.pt',weights_only=True)['model']);m.eval()
 out[name]={f'{n}-{p}':check(m,n,p) for n,p in [(64,16),(64,32),(32,16)]}
(HERE/'alignment.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out['static-key-43']['64-16'],indent=2))
