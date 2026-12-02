"""Independent NumPy replay for all primary fresh-bank schedule endpoints."""
import hashlib,json,sys,statistics
from pathlib import Path
import numpy as np
import base_audit as a
ROOT=Path(__file__).resolve().parent
# Independent archived torch storage reader and primitive NumPy layer implementations.
def forward(w,x,h,mode):
 q=a.linear(w,x[:,0:1],'enc');rows=a.linear(w,x[:,1:],'enc');out=[]
 if 'block.q.weight' in w:blocks=[w]
 else:blocks=[{k.replace(f'blocks.{i}.','block.',1):v for k,v in w.items() if k.startswith(f'blocks.{i}.')} for i in range(4)]
 if mode=='averaged' and len(blocks)>1:blocks=[{k:np.mean([z[k] for z in blocks],axis=0,dtype=np.float32) for k in blocks[0]}]
 for t in range(h):
  if len(blocks)==1:b=0
  elif mode.startswith('single'):b=int(mode[-1])
  elif mode.startswith('rotate'):b=(t+int(mode[-1]))%4
  else:raise ValueError(mode)
  q=a.block(blocks[b],q,np.concatenate([q,rows],1));out.append(a.linear(w,a.norm(w,q[:,0],'final'),'out'))
 return np.stack(out,1)
def bank(n,h,kind,N,split):
 seed=2061200+10000*split+100*n+h+100000*int(kind=='long');x,f,s,_=a.gen(seed,n,N,kind=='long');y=a.oracle(x,h);return x,y

def calc(w,h,mode,x,y):
 z=np.concatenate([forward(w,xx,h,mode) for xx in np.array_split(x,8)]);ok=z.argmax(-1)==y;p=a.softmax(z[:,-1]);return dict(correct=int(ok[:,-1].sum()),all_steps=int(ok.all(1).sum()),traj=ok.sum(0).tolist(),expected=float(p[np.arange(len(y)),y[:,-1]].mean()),bank_sha256=hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest())

def run():
 allr=[];checks=0;dif=[];maxdiff=0
 for phase in ('frozen','train'):
  records=[json.loads(p.read_text()) for p in sorted((ROOT/'results'/phase).glob('*.json'))];assert len(records)==24
  if phase=='train':
   for seed in (42,43,44):
    rr=[d for d in records if d['seed']==seed];assert len(rr)==8
    for k in ('updates','attempts','data_digest','noise_digest','action_digest','node_ticks','attention_pair_ticks'):assert len({d['counts'][k] for d in rr})==1,(seed,k)
    assert len({d['schedule_hash'] for d in rr})==1
    for d in rr:
     assert np.array(d['phase_counts']).sum()==d['counts']['node_ticks']
  for p in sorted((ROOT/'results'/phase).glob('*.json')):
   d=json.loads(p.read_text());wp=(ROOT/'source_weights'/'results'/p.name if phase=='frozen' else p).with_suffix('.pt');w=a.load_pt(wp);assert a.digest(w)==d.get('weights_hash',d.get('final'))
   for mode in ('rotate0','single3','averaged'):
    if mode not in d['eval']:continue
    for n,h,kind in ((8,4,'random'),(16,11,'long'),(16,15,'long')):
     x,y=bank(n,h,kind,512,1);ref=d['eval'][mode][f'{n}-{h}-{kind}'];z=calc(w,h,mode,x,y);assert z['bank_sha256']==ref['bank_sha256'];checks+=1
     delta=abs(ref['expected']-z['expected']);maxdiff=max(maxdiff,delta)
     if any(z[k]!=ref[k] for k in ('correct','all_steps','traj')):dif.append(dict(file=str(p.relative_to(ROOT)),mode=mode,bank=f'{n}-{h}-{kind}',observed={k:z[k] for k in ('correct','all_steps','traj')},reference={k:ref[k] for k in ('correct','all_steps','traj')}))
   vals=d['native_selection']; assert d['selected']==max(vals,key=lambda k:sum(vals[k]))
   allr.append(dict(phase=phase,file=p.name))
 print(json.dumps(dict(records=len(allr),verified_panels=checks,max_expected_difference=maxdiff,integer_mismatches=dif),indent=2))
if __name__=='__main__':run()
