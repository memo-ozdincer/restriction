"""Recompute persistent/first exact latency and all-position recovery from immutable error masks."""
import json,pathlib
import numpy as np
p=pathlib.Path('results');results={}
for f in sorted(p.glob('*/raw.npz')):
 d=np.load(f);mode=f.parent.name;out={}
 for W in (128,512):
  k=f'w{W}';key=k+'_original_errors'
  if key not in d:continue
  orig=d[key];ids=d[k+'_ids'];rows=[]
  def latency(err):
   T=err.shape[1]-1;idx=np.arange(T+1).reshape(1,-1,*([1]*(err.ndim-2)))
   ok=~err
   first=np.where(ok.any(1),np.argmax(ok,axis=1),T+1)
   persist=np.where(ok[:,-1],np.maximum(0,np.where(err,idx,-1).max(1)+1),T+1)
   return first,persist
  for j in (W//8,W//2,7*W//8):
   re=d[f'{k}_j{j}_reset_errors'][:,:W+1]
   re_first,re_persist=latency(re);rf,rp=latency(re.any(2))
   for age in (W//8,W//2,W):
    ca=d[f'{k}_j{j}_a{age}_carry_errors'];cf,cp=latency(ca.any(2));cb_first,cb_persist=latency(ca)
    pre=~orig[:,age].any(1);no=~orig[:,age:age+W+1].any((1,2));qr=~re[:,-1].any(1);qual=pre&no&qr
    def sel(x):return x[qual].tolist()
    rows.append(dict(position=j,age=age,qualified_ids=ids[qual].tolist(),carry_word_first=cf.tolist(),carry_word_persistent=cp.tolist(),reset_word_first=rf.tolist(),reset_word_persistent=rp.tolist(),qualified_carry_word_first=sel(cf),qualified_carry_word_persistent=sel(cp),qualified_reset_word_first=sel(rf),qualified_reset_word_persistent=sel(rp),qualified_carry_bit_first_median=np.median(cb_first[qual],axis=0).tolist() if qual.any() else None,qualified_carry_bit_persistent_median=np.median(cb_persist[qual],axis=0).tolist() if qual.any() else None,qualified_reset_bit_first_median=np.median(re_first[qual],axis=0).tolist() if qual.any() else None,qualified_reset_bit_persistent_median=np.median(re_persist[qual],axis=0).tolist() if qual.any() else None,qualified_prefix_error_ticks=int(ca[qual,:,:j].sum()),qualified_prefix_any_error_cases=int(ca[qual,:,:j].any((1,2)).sum()),failure_cases=[dict(id=int(ids[i]),error_counts=ca[i].sum(1).tolist(),final_error_positions=np.flatnonzero(ca[i,-1]).tolist(),reset_persistent_tick=int(rp[i]),carry_persistent_tick=int(cp[i])) for i in np.flatnonzero(qual&ca[:,-1].any(1))]))
  out[str(W)]=rows
 results[mode]=out
# Every case/position/tick raw mask retained separately; these are direct deterministic summaries.
pathlib.Path('latency.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
