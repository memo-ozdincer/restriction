import json,itertools,hashlib,time
from pathlib import Path
import numpy as np,torch
import run as r
HERE=Path(__file__).resolve().parent
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
def independent(f,p):
 y=np.empty_like(f)
 for i,row in enumerate(f):
  for j in range(len(row)):
   x=j
   for _ in range(p):x=int(row[x])
   y[i,j]=x
 return y
def model(folder,arch):
 m=r.Model(arch);m.load_state_dict(torch.load(folder/'final.pt',weights_only=True)['model'],strict=True);m.eval();return m
def raw_verify(m,path):
 z=np.load(path);keys=[k[:-4] for k in z.files if k.endswith('_ids') and k!='cf_ids' and k!='large_ids'];out={}
 for k in keys:
  ids,f,y,pa=[z[k+s] for s in ('_ids','_f','_y','_pred')];n,p,_=k.split('-');p=int(p)
  assert np.array_equal(y,independent(f,p));pred=r.pred(m,ids,f,p,torch.device('cpu'),max(1,min(32,32768//int(n))))
  assert np.array_equal(pred,pa),(k,int((pred!=pa).sum()))
  out[k]=dict(cases=len(f),whole=int((pred==y).all(1).sum()),nodes=int((pred==y).sum()))
 if 'cf_ids'in z.files:
  ids,f,g,y,yy,a,b=[z['cf_'+k] for k in ('ids','f','g','y','yy','a','b')];p=f.shape[1]//2
  assert np.array_equal(y,independent(f,p)) and np.array_equal(yy,independent(g,p))
  assert np.array_equal(a,r.pred(m,ids,f,p,torch.device('cpu'))) and np.array_equal(b,r.pred(m,ids,g,p,torch.device('cpu')))
  out['cf']=dict(n=len(f),both=int(((a==y).all(1)&(b==yy).all(1)).sum()))
 return out
def compare_tree(m,n,p):
 ids,f,y=r.bank(n,p,'cycle',128,991000+100*n+p);d=int(np.log2(p));dev=torch.device('cpu')
 trace=r.pred(m,ids,f,p,dev,bs=16,trace=True)
 true=np.stack([independent(f,2**t) for t in range(d+1)],1);a=np.arange(n)[None,:];counts=[];refresh=f.copy()
 for t in range(d+1):
  got=trace[:,t];truth=true[:,t];corr=got==truth;rr=r.pred(m,ids,refresh,1 if t==0 else 2,dev,bs=16)
  # Refreshed input to p2 every later iteration: previous model output, not oracle.
  refresh=rr
  if t==0: # p1 is model's own original decoded input map
   rec=dict(t=t,p=2**t,native_whole=int(corr.all(1).sum()),native_nodes=int(corr.sum()),refreshed_whole=int((refresh==truth).all(1).sum()),refreshed_nodes=int((refresh==truth).sum()))
  else:
   prev=true[:,t-1];pr=trace[:,t-1];before=(pr==prev)
   second=np.take_along_axis(before,prev,axis=1);both=before&second
   bad=~corr;native_last_exact=before.all(1)
   oracle_one=r.pred(m,ids,prev,2,dev,bs=16)
   rec=dict(t=t,p=2**t,native_whole=int(corr.all(1).sum()),native_nodes=int(corr.sum()),wrong_total=int(bad.sum()),wrong_both_prev_correct=int((bad&both).sum()),prev_whole_exact=int(native_last_exact.sum()),prev_whole_exact_now_wrong=int((native_last_exact&~corr.all(1)).sum()),refreshed_whole=int((refresh==truth).all(1).sum()),refreshed_nodes=int((refresh==truth).sum()),oracle_one_step_whole=int((oracle_one==truth).all(1).sum()),oracle_one_step_nodes=int((oracle_one==truth).sum()))
  counts.append(rec)
 # exact model outputs after final fresh reconstruction recursively
 return counts,dict(ids=ids,f=f,trace=trace,true=true,refresh_final=refresh)
def check_train(seed,raw,report):
 z,cf=r.sets();ex=set()
 for key,(ids,f,y) in z.items():ex.update(r.digest(ids,f,int(key.split('-')[1])))
 for f in (cf[1],cf[2]):ex.update(r.digest(cf[0],f,8))
 rng=np.random.default_rng(18000+seed);arr=[];hh=hashlib.sha256()
 for _ in range(report['steps']):
  n=int(rng.choice((8,16)));p=int(rng.choice((1,2,4,8)));ids,f,y=r.gen(rng,r.B,n,p);hs=r.digest(ids,f,p)
  while set(hs)&ex:ids,f,y=r.gen(rng,r.B,n,p);hs=r.digest(ids,f,p)
  hh.update(b''.join(hs));arr.append(np.frombuffer(b''.join(hs),dtype='S32'))
 assert np.array_equal(np.asarray(arr),raw['train_identity']);assert hh.hexdigest()==report['training_identity_sha']
 return hh.hexdigest()
def main():
 reports={};allraw={};audited=set()
 for folder in sorted(HERE.glob('*-key-*')):
  if not folder.is_dir():continue
  report=json.loads((folder/'report.json').read_text());seed,arch=report['seed'],report['arch'];m=model(folder,arch);assert r.sh(m)==report['final_hash']
  native=raw_verify(m,folder/'native.npz')
  training=check_train(seed,np.load(folder/'native.npz'),report)
  if report['qualified']:
   ood=raw_verify(m,folder/'ood.npz');counts={}
   for n,p in [(32,16),(64,16),(64,32)]:
    c,raw=compare_tree(m,n,p);key=f'{n}-{p}';counts[key]=c
    for k,v in raw.items():allraw[folder.name+'_'+key+'_'+k]=v
  else:ood=None;counts=None
  reports[folder.name]=dict(native=native,ood=ood,train_sha_verified=training,model_sha_verified=report['final_hash'],frozen_composition_audit=counts)
 (HERE/'audit.json').write_text(json.dumps(reports,indent=2)+'\n');np.savez_compressed(HERE/'diagnostic_raw.npz',**allraw)
 print('verified',len(reports),'full endpoint replay; frozen composition audits')
 for k,v in reports.items():
  if v['frozen_composition_audit']:
   print(k,[(p,cs[-1]) for p,cs in v['frozen_composition_audit'].items()])
if __name__=='__main__':main()
