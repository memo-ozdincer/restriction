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
p=np.load(ROOT/'relabel_gate_raw.npz')
assert np.array_equal(scalar(p['f'][:,:-1]),p['truth']);assert np.array_equal(scalar(p['f']),p['final'])
assert np.array_equal(np.take_along_axis(p['f'][:,-1],p['own'],1),p['relabel'])
count={}
for p in sorted((ROOT/'gpu_1479402').glob('*_samples.json')):
 rows=json.load(p.open());c=0
 for r in rows:
  f=np.asarray(r['f']);y=scalar(f);assert np.array_equal(y,r['true_y']);c+=y.size
  if r['donor_own'] is None:
   assert np.array_equal(y,r['target']);continue
  prior=scalar(f[:,:-1]);assert np.array_equal(prior,r['donor_truth'])
  pseudo=np.take_along_axis(f[:,-1],np.asarray(r['donor_own']),1)
  if p.name.startswith('relabel_'):assert np.array_equal(pseudo,r['target']) and np.array_equal(y,r['alternate'])
  else:assert np.array_equal(y,r['target']) and np.array_equal(pseudo,r['alternate'])
  c+=pseudo.size+prior.size
 count[p.name]=c
a=json.load((ROOT/'gpu_1479402/true_suffix_samples.json').open());b=json.load((ROOT/'gpu_1479402/relabel_samples.json').open())
assert len(a)==len(b)
for p,q in zip(a,b):
 for k in ('ix','ids','f','true_y','donor_own','donor_truth'):assert p[k]==q[k]
count['same_frozen_donor_and_input_sampled_updates']=len(a)
(ROOT/'verified_relabel.json').write_text(json.dumps(count,indent=2)+'\n');print(count)
