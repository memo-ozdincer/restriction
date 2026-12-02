"""Independent tensor-storage/NumPy replay; verifies new bank and training matching."""
import sys,json,hashlib,collections
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(ROOT));import audit as p
A=p.a

def controller(w,c,kind,x,h):
 q=A.linear(w,x[:,0:1],'enc');rows=A.linear(w,x[:,1:],'enc');blocks=[{k.replace(f'blocks.{i}.','block.',1):v for k,v in w.items() if k.startswith(f'blocks.{i}.')} for i in range(4)];out=[];choices=[]
 for t in range(h):
  if kind=='global':act=np.full(len(x),np.argmax(c['bias']))
  else:
   z=q[:,0]-q[:,0].mean(-1,keepdims=True);z=z/np.sqrt((z*z).mean(-1,keepdims=True)+1e-5);act=(z@np.asarray(c['linear.weight'],'f').T+np.asarray(c['linear.bias'],'f')).argmax(-1)
  qq=np.zeros_like(q)
  for b in range(4):
   ids=np.flatnonzero(act==b)
   if len(ids):qq[ids]=A.block(blocks[b],q[ids],np.concatenate([q[ids],rows[ids]],1))
  q=qq;out.append(A.linear(w,A.norm(w,q[:,0],'final'),'out'));choices.append(act)
 return np.stack(out,1),np.stack(choices,0)

D=[];maxdiff=0;checks=0
for path in sorted((ROOT/'followup/results/average').glob('*.json')):
 r=json.loads(path.read_text());ws=A.load_pt(path.with_suffix('.pt'));assert set(r['weights'])==set(ws)
 for k in ('updates','attempts','data_digest','noise_digest','action_digest','node_ticks','attention_pair_ticks'):assert r['cts']['hard'][k]==r['cts']['independent'][k]
 for k,w in ws.items():
  assert A.digest(w)==r['weights'][k]
  for n,h,kind in ((8,4,'random'),(16,15,'long')):
   x,y=p.bank(n,h,kind,512,2);z=p.calc(w,h,'rotate0',x,y);ref=r['eval'][k][f'{n}-{h}-{kind}'];assert z['bank_sha256']==ref['bank_sha256'];checks+=1;maxdiff=max(maxdiff,abs(z['expected']-ref['expected']))
   if any(z[j]!=ref[j] for j in ('correct','all_steps','traj')):D.append(dict(file=path.name,variant=k,bank=f'{n}-{h}',actual=z,ref=ref))
rs=[]
for path in sorted((ROOT/'followup/results/scheduler').glob('*.json')):
 r=json.loads(path.read_text());rs.append(r)
 source=ROOT/r['source'];w=A.load_pt(source.with_suffix('.pt'));assert A.digest(w)==r['backbone_hash']
 for n,h,kind in ((8,4,'random'),(16,15,'long')):
  x,y=p.bank(n,h,kind,512,2);a=[controller(w,r['controller'],r['mode'],z,h) for z in np.array_split(x,8)];z=np.concatenate([q[0] for q in a]);act=np.concatenate([q[1] for q in a],axis=1);ok=z.argmax(-1)==y;ref=r['eval'][f'{n}-{h}-{kind}'];assert hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest()==ref['bank_sha256'];checks+=1;maxdiff=max(maxdiff,abs(float(A.softmax(z[:,-1])[np.arange(len(y)),y[:,-1]].mean())-ref['expected']))
  obs=dict(correct=int(ok[:,-1].sum()),all_steps=int(ok.all(1).sum()),traj=ok.sum(0).tolist(),choices=[np.bincount(q,minlength=4).tolist() for q in act]);
  if any(obs[j]!=ref[j] for j in obs):D.append(dict(file=path.name,bank=f'{n}-{h}',actual=obs,ref={j:ref[j] for j in obs}))
assert len(rs)==48
for source in {r['source'] for r in rs}:
 a=[r for r in rs if r['source']==source];assert len(a)==2
 for k in ('task_hash','action_hash','backbone_hash'):assert a[0][k]==a[1][k]
 for k in ('updates','attempts','node_ticks','attention_pair_ticks'):assert a[0]['counts'][k]==a[1]['counts'][k]
print(json.dumps(dict(averaging_records=6,scheduler_records=len(rs),verified_panels=checks,max_expected_difference=maxdiff,integer_mismatches=D),indent=2))
