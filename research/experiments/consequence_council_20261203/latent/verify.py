# Pure numpy scalar composition audit; no importing model/trainer.
from pathlib import Path
import numpy as np,json
ROOT=Path(__file__).parent
def scalar(f):
 b,L,n=f.shape;y=np.empty((b,n),int)
 for j in range(b):
  for i in range(n):
   v=i
   for t in range(L):v=int(f[j,t,v])
   y[j,i]=v
 return y
tot={}
for folder in (ROOT/'frozen_local', ROOT/'gpu_1479379', ROOT/'gpu_1479388', ROOT/'independent_ids', ROOT/'gpu_1479402'):
 if not folder.exists():continue
 for p in sorted(folder.glob('*_eval.npz')):
  a=np.load(p);report=json.load(p.with_suffix('.json').open());count=0
  for k,v in report.items():
   y,yy=scalar(a[k+'_f']),scalar(a[k+'_g']);assert np.array_equal(y,a[k+'_y']) and np.array_equal(yy,a[k+'_yy'])
   assert (y!=yy).any(1).all();count+=y.size+yy.size
   for mode,r in v.items():
    pred,changed=a[k+'_'+mode+'_pred'],a[k+'_'+mode+'_changed'];ok=(pred==y).all(1);oq=(changed==yy).all(1)
    assert (int(ok.sum()),int(oq.sum()),int((ok&oq).sum()),int((pred==y).sum()))==(r['exact'],r['changed_exact'],r['both'],r['rows'])
    sp,sq=a[k+'_'+mode+'_swappred'],a[k+'_'+mode+'_swapchanged'];so=(sp==y).all(1);ss=(sq==yy).all(1);assert (int(so.sum()),int((so&ss).sum()))==(r['final_swap_exact'],r['final_swap_both'])
    assert np.array_equal(a[k+'_'+mode+'_stage'][:,-1],pred)
  tot[str(p.relative_to(ROOT))]=count
for p in sorted((ROOT/'frozen_local').glob('audit_*.npz')):
 a=np.load(p);f=a['f'];y=scalar(f);assert np.array_equal(y,a['y']);assert np.array_equal(a['truth'][:,-1],y)
 for t in range(1,f.shape[1]):
  z=scalar(f[:,:t+1]);assert np.array_equal(z,a['truth'][:,t-1])
 tot[str(p.relative_to(ROOT))]=int(a['truth'].size)
a=np.load(ROOT/'frozen_local/roles_raw.npz')
for k in [k[:-4] for k in a.files if k.endswith('_ids')]:
 f=a[k+'_f'];y,yy=scalar(f[0]),scalar(f[1]);assert np.array_equal(y,a[k+'_y']);assert np.array_equal(yy,a[k+'_yy'])
 truth=np.take_along_axis(yy,y,1);assert np.array_equal(truth,a[k+'_truth']);tot['roles_'+k]=truth.size
for p in sorted((ROOT/'gpu_1479379').glob('*_samples.json')):
 rows=json.load(p.open());swaps=0
 for v in rows:
  f=np.asarray(v['f']);assert np.array_equal(scalar(f),v['y'])
  for q in v['swap']:
   pp=np.asarray(q['partner']);pr=np.asarray(q['pred']);c=np.asarray(q['confidence']);B,N=pp.shape;rr,cc=np.where(pp!=np.arange(B)[:,None]);assert (pr[rr,cc]==pr[pp[rr,cc],cc]).all();assert (c[rr,cc]>=.8).all() and (c[pp[rr,cc],cc]>=.8).all();swaps+=len(rr)
 tot['validated_own_matches_'+p.name]=swaps
(ROOT/'verified.json').write_text(json.dumps(tot,indent=2)+'\n');print(tot)
