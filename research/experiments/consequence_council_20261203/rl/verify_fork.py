from pathlib import Path
import json
import numpy as np
from verify import power
p=Path(__file__).resolve().parent/'fork-results';summary={}
for d in sorted(p.iterdir()):
 if not d.is_dir():continue
 r=json.loads((d/'report.json').read_text());nraw=0
 for name,krep in [('eval.npz','eval'),('source_eval.npz','source_eval')]:
  neq=0
  with np.load(d/name) as z:
   for k in z.files:
    if not k.endswith('_f'):continue
    base=k[:-2];f=z[k]
    if base.endswith('-pair'):
     assert np.array_equal(power(f,2),z[base+'_y']);assert np.array_equal(power(z[base+'_g'],2),z[base+'_yy'])
     n=int(((z[base+'_pa']==z[base+'_y']).all(1)&(z[base+'_pb']==z[base+'_yy']).all(1)).sum());neq+=2*f.size
    else:
     pw=int(base.split('-')[1]);assert np.array_equal(power(f,pw),z[base+'_y'])
     n=int((z[base+'_pred']==z[base+'_y']).all(1).sum());neq+=f.size
    assert n==r[krep][base],(d,base,n,r[krep][base])
  assert neq==75264
 with np.load(d/'raw.npz') as z:
  h=z['history']
  for k in z.files:
   if not k.endswith('_f'):continue
   tag=k[:-2];f=z[k];y=z[tag+'_y'];a=z[tag+'_actions'];rw=z[tag+'_rewards'];t=int(tag)
   assert np.array_equal(y[0],power(f,1)) and np.array_equal(y[1],power(f,2));assert np.array_equal(rw,(a==y[:,:,None]).all(-1));nraw+=rw.size
   assert h[t,2]==rw[0].sum() and h[t,3]==rw[1].sum()
   nonid=(y[1]!=np.arange(f.shape[1])).any(1);assert h[t,6]==rw[1,nonid].sum()
 if r['mode'] in ('freeze','reset-freeze'):assert r['core_final']==r['core_init']==r['source_core'] and r['retrieval']==r['source_retrieval']
 summary[d.name]=dict(raw_samples=nraw,eval_labels=75264,source_eval_labels=75264,all_rewards_and_labels_verified=True)
for s in (42,43):
 reports=[json.loads((p/f'{m}-{s}'/'report.json').read_text()) for m in ('continue','freeze','reset-freeze','reset-all','pristine')]
 for k in ('source_sha','source_core','data_sha','uniform_sha','physical_proposals'):assert len({r[k] for r in reports})==1,k
 assert reports[2]['init_sha']==reports[3]['init_sha']
(p/'verified.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary)
