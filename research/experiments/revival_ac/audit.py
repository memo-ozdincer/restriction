import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import hashlib,json,sys
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.sparse import csr_matrix
import train as b
P=Path(__file__).parent/'results'
b.CAP=11;b.ST,b.T,b.L=b.graph(b.CAP);b.BANK,b.D,b.LOW=b.make_bank(b.ST,b.T,b.L,b.CAP);b.F=b.encode(b.ST)
assert hashlib.sha256(b.T.tobytes()).hexdigest()==json.loads((P/'bank.json').read_text())['transition_sha256']
N=len(b.ST);ix=np.flatnonzero(b.T.ravel()>=0);row=ix//b.A;col=b.T.ravel()[ix];goal=b.L==2;low=b.LOW>=0
ct={b.canon(b.ST[t['root']]):t for t in b.BANK if t['label']=='barrier'}
ids=np.flatnonzero((b.L==10)&(b.LOW<0))
test=[i for i in ids if ct[b.canon(b.ST[i])]['split']=='test']
arms=['ordinary','branch','branch-full-norm','adaptive','adaptive-full-norm']
out=[];replayed=0
for seed in (42,43,44,45):
 data=json.loads((P/f'seed{seed}.json').read_text())
 prior=json.loads((Path(__file__).parents[1]/'ac_gateway_credit/switch_results'/f'seed{seed}.json').read_text())
 assert data['fork']==prior['fork']
 for arm in arms:
  for stage in ('switch','final'):
   key=arm+('-switch' if stage=='switch' else '-then-ordinary')
   saved=data['arms'][key]
   if arm.startswith('branch'):
    assert saved['final_digest']==prior['arms'][key]['final_digest'],(seed,key)
   for z in saved['evaluation']:
    for k in ('win_example','fail_example'):
     if k in z:
      end=b.replay(b.ST[z['root']],z[k],11);assert (b.length(end)==2)==(k=='win_example');replayed+=1
   path=P/f'seed{seed}-{arm if stage=="switch" else arm+"-then-ordinary"}{"-switch" if stage=="switch" else ""}.npz'
   p=b.Policy(seed)
   with np.load(path) as z:p.w=[z[f'w{i}'] for i in range(4)]
   prob=np.concatenate([p.probs(np.arange(i,min(i+8192,N))) for i in range(0,N,8192)]).astype(float);prob/=prob.sum(1,keepdims=True)
   pm=csr_matrix((prob.ravel()[ix],(row,col)),shape=(N,N))
   val=goal.astype(float);ent=low.astype(float)
   for _ in range(64):
    val=pm@val;val[goal]=1;ent=pm@ent;ent[low]=1
   assert np.all(ent+1e-12>=val)
   rs=[]
   for t in b.BANK:
    if t['split']=='test':
     i=t['root'];rs.append(dict(root=i,label=t['label'],win=float(val[i]),entry=float(ent[i])))
   full=[dict(root=int(i),pair=ct[b.canon(b.ST[i])]['pair'],rep=int(i)==ct[b.canon(b.ST[i])]['root'],win=float(val[i]),entry=float(ent[i])) for i in test]
   out.append(dict(seed=seed,arm=arm,stage=stage,rows=rs,full=full))
   (P/'exact_audit.json').write_text(json.dumps(dict(results=out,replayed=replayed)))
   print(seed,arm,stage,'done',flush=True)
