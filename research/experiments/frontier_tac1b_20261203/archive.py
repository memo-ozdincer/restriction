"""Verify shared-LR replay and losslessly compact exact per-step values."""
from pathlib import Path
import numpy as np,json,sys
p,a=map(Path,sys.argv[1:])
for f in ('anchor.npz','bank.npz'):
 x=np.load(p/'results'/f); y=np.load(a/f)
 assert x.files==y.files and all(np.array_equal(x[k],y[k]) for k in x.files)
for name in ('pos_anchor','rft_anchor','signed_anchor'):
 for scale in ('0.3','1'):
  n=f'{name}_{scale}'
  x=json.load(open(p/'results'/n/'report.json')); y=json.load(open(a/'results'/n/'report.json'))
  assert all(x['metrics'][k]==z for k,z in y['metrics'].items())
  assert x['history']==y['history'],n
  xx=np.load(p/'results'/n/'final.npz'); yy=np.load(a/'results'/n/'final.npz')
  assert all(np.array_equal(xx[k],yy[k]) for k in xx.files)
print('All 6 shared-LR runs bitwise weights, exact diagnostics and q reports matched original.')
pack={}
for f in sorted((p/'results').glob('*/report.json')):
 a=json.load(open(f)); name=f.parent.name
 for k in ('test','hard_train','gold'):
  pack[f'{name}/{k}_per_root_q']=np.asarray([a['metrics'][str(i)][k]['per_root_q'] for i in range(161)])
 hs=list(a['history'][0])
 pack[f'{name}/history_fields']=np.array(hs)
 pack[f'{name}/history']=np.array([[z[k] for k in hs] for z in a['history']])
 for k in ('test','hard_train','gold','easy_pool','all'):
  fields=['n','mean','q01','q90','greedy_exact']
  pack[f'{name}/{k}_fields']=np.array(fields)
  pack[f'{name}/{k}_summary']=np.array([[a['metrics'][str(i)][k][f] for f in fields] for i in range(161)])
np.savez_compressed(p/'all_step_diagnostics.npz',**pack)
