"""Actual qualified pointer checkpoints, same heldout structures in supported fixed 16-label alphabet."""
import importlib.util,time,json
from pathlib import Path
import numpy as np,torch
import run as new
HERE=Path(__file__).resolve().parent;BASE=HERE.parent.parent/'ut_frontier_pilot'
spec=importlib.util.spec_from_file_location('old_pointer',BASE/'run.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
def oldenc(f,labels):
 N,n=f.shape;I=np.eye(16,dtype=np.float32);vals=np.take_along_axis(labels,f,1)
 x=np.zeros((N*n,n+1,33),np.float32)
 for j in range(N):
  for k in range(n):
   z=x[j*n+k];z[0,labels[j,k]]=1;z[0,-1]=1;z[1:,:16]=I[labels[j]];z[1:,16:32]=I[vals[j]]
 return x
@torch.no_grad()
def ev(m,f,y,p,labels):
 n=f.shape[1];x=oldenc(f,labels);start=time.perf_counter();z=[]
 for i in range(0,len(x),128):z.append(m(torch.from_numpy(x[i:i+128]),p).argmax(-1).numpy())
 pred_label=np.concatenate(z).reshape(len(f),n);elapsed=time.perf_counter()-start
 pred=(pred_label[...,None]==labels[:,None,:]).argmax(-1)
 absent=(pred_label[...,None]!=labels[:,None,:]).all(-1)
 pred[absent]=-1
 good=pred==y
 return dict(n=len(f),whole=int(good.all(1).sum()),node=int(good.sum()),nodes=int(good.size),query_ticks=int(len(f)*n*p),attention_pairs=int(len(f)*n*p*(n+1)),elapsed_model_forward_s=elapsed),pred
z,cf=new.sets();res={};raw={}
for seed in (42,43,44):
 m=old.Model('static');m.load_state_dict(torch.load(BASE/f'results/prefix-static-{seed}-ce.pt',weights_only=True)['model']);m.eval()
 r={}
 for key,(ids,f,y) in z.items():
  n,p,_=key.split('-');n,p=int(n),int(p);rng=np.random.default_rng(972810+p);labels=np.asarray([rng.choice(16,n,replace=False) for i in range(len(f))])
  score,pred=ev(m,f,y,p,labels);r[key]=score;raw[f'{seed}_{key}_pred']=pred;raw[f'{seed}_{key}_labels']=labels
 ids,f,g,y,yy=cf;labels=np.asarray([np.random.default_rng(991110+i).permutation(16) for i in range(len(f))]);ra,a=ev(m,f,y,8,labels);rb,b=ev(m,g,yy,8,labels);r['cf']=dict(n=len(f),both=int(((a==y).all(1)&(b==yy).all(1)).sum()),first=ra,second=rb)
 raw[f'{seed}_cf_a']=a;raw[f'{seed}_cf_b']=b;raw[f'{seed}_cf_labels']=labels
 res[str(seed)]=r
# Classical timings and exact agreement. Reuse identical native banks and registered size ladder, including conditional large target timing.
classical={}
for n,p in [(16,1),(16,8),(64,16),(64,32),(128,64),(1024,256)]:
 ids,f,y=new.bank(n,p,'cycle',128,991000+100*n+p);s=time.perf_counter();a=new.powseq(f,p);seq=time.perf_counter()-s
 s=time.perf_counter();b=new.powjump(f,p);jump=time.perf_counter()-s
 assert np.array_equal(a,y) and np.array_equal(b,y)
 classical[f'{n}-{p}']=dict(cases=len(f),all_exact=True,seq_index_reads=len(f)*n*p,jump_squarings=len(f)*n*int(np.log2(p)),jump_initial_records=len(f)*n,reported_ref_numpy_extra_final_gather=len(f)*n,seq_wall_s=seq,jump_wall_s=jump)
(HERE/'baseline.json').write_text(json.dumps(dict(old=res,classical=classical),indent=2)+'\n')
np.savez_compressed(HERE/'baseline.npz',**raw)
print(json.dumps(dict(old=res,classical=classical)))
