import numpy as np,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
z=np.load(HERE/'assignment_scale_raw.npz');reports=json.loads((HERE/'assignment_scale.json').read_text())['models']
def power(f,p):
 y=np.tile(np.arange(f.shape[1]),(len(f),1))
 for _ in range(p):y=np.take_along_axis(f,y,axis=1)
 return y
res={}
for name,banks in reports.items():
 out={}
 for kind,r in banks.items():
  key=name+'_'+kind;ids,f,truth=[z[key+'_'+k] for k in ('ids','f','truth_all')]
  assert np.array_equal(np.stack([power(f,2**t) for t in range(9)],1),truth)
  q=z[key+'_assignment_refresh_all'];a=z[key+'_native_assignment'];assert all(len(np.unique(row))==1024 for row in q.reshape(-1,1024)) and all(len(np.unique(row))==1024 for row in a)
  for t in range(9):
   ok=q[:,t]==truth[:,t];ss=r['assignment_refresh_stages'][str(2**t)];assert ok.sum()==ss['nodes'] and ok.all(1).sum()==ss['whole']
  for suffix,score in [('native_greedy','native_greedy'),('native_assignment','native_assignment'),('greedy_refresh','greedy_refresh'),('hybrid_assignment_p1','hybrid_assignment_p1'),('hybrid_greedy_p1','hybrid_greedy_p1')]:
   pa=z[key+'_'+suffix];good=pa==truth[:,-1];assert good.sum()==r[score]['nodes'] and good.all(1).sum()==r[score]['whole']
  assert np.array_equal(power(q[:,0],256),z[key+'_hybrid_assignment_p1'])
  out[kind]=dict(verified_stage_labels=int(truth.size),verified_bijections=int(q.shape[0]*q.shape[1]+len(a)),final_whole=r['assignment_refresh']['whole'])
 res[name]=out
(HERE/'verify_assignment_scale.json').write_text(json.dumps(res,indent=2)+'\n')
print('all scale stages and labels verified')
