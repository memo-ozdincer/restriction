import argparse,hashlib,importlib.util,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
def module(name,file):
 s=importlib.util.spec_from_file_location(name,ROOT/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def hash_(a):return hashlib.sha256(np.asarray(a).tobytes()).hexdigest()
def stats(e,x,ch,call):
 T,B,N,H=e.shape;z=e.astype('d');y=np.argmax(x[:,:,0:2],axis=2)
 # Independently derive labels only from visible inputs and graph.
 for i in range(N-1,-1,-1):
  a,b=ch[i]
  if a>=0:y[:,i]=1-y[:,a]*y[:,b]
 def corr(a,b):
  a=a.ravel();b=b.ravel();return float(np.corrcoef(a,b)[0,1]) if a.std() and b.std() else None
 return dict(update=call,shape=list(e.shape),sha256=hash_(e),mean=float(z.mean()),std=float(z.std()),minimum=float(z.min()),maximum=float(z.max()),tick_lag=corr(z[1:],z[:-1]),rollout_lag=corr(z[:,1:],z[:,:-1]),node_lag=corr(z[:,:,1:],z[:,:,:-1]),channel_lag=corr(z[:,:,:,1:],z[:,:,:,:-1]),root_label_corr=corr(z.mean((0,2,3)),y[:,0]),same_group_first_pair_corr=corr(z[:,::8],z[:,1::8]),equal_adjacent_rollout=int(np.all(z[:,1:]==z[:,:-1],axis=(0,2,3)).sum()),first_24=z.ravel()[:24].tolist(),label_count=np.bincount(y[:,0],minlength=2).tolist())
def main(a):
 old=json.loads(Path(a.source).read_text());tiny=a.kind=='tiny';m=module('trainer','capacity.py' if tiny else 'nand.py');orig=m.forward;records=[];calls=0;noise_calls=0;eval_calls=0;eval_noisy=0;calibration=0
 def wrapped(w,x,ch,ticks,noise=None,cache=False,*args,**kwargs):
  nonlocal calls,noise_calls,eval_calls,eval_noisy,calibration
  out=orig(w,x,ch,ticks,noise,cache,*args,**kwargs)
  if cache:
   calls+=1
   if noise is not None:
    noise_calls+=1
    if calls in (1801,1802,2000,2400,3000):records.append(stats(noise,x,ch,calls))
  else:
   # Original trainer has 2 calibration calls per update as well as evaluation.
   if not tiny and calls<3000 and len(x)==192:calibration+=1
   elif noise is None:eval_calls+=1
   else:eval_noisy+=1
  return out
 m.forward=wrapped
 temp=Path(a.out).with_suffix('.replay.json')
 if tiny:m.run('nand',old['seed'],old['mode'],3000,1800,str(temp),2,False)
 else:
  from types import SimpleNamespace
  c=old['config'].copy();c['out']=str(temp);m.run(SimpleNamespace(**c))
 new=json.loads(temp.read_text());diff={k:float(np.max(np.abs(np.asarray(v)-np.asarray(new['weights'][k])))) for k,v in old['weights'].items()}
 R=dict(kind=a.kind,seed=old['seed'],mode=old['mode'],source_sha256=hashlib.sha256(Path(a.source).read_bytes()).hexdigest(),weights_max_abs_diff=diff,weights_exact=all(v==0 for v in diff.values()),fork_exact=old.get('fork',old.get('fork_hash'))==new.get('fork',new.get('fork_hash')),counts_exact=old['counts']==new['counts'],eval_exact=old['eval']==new['eval'],cache_calls=calls,noise_calls=noise_calls,eval_clean_calls=eval_calls,eval_noisy_calls=eval_noisy,calibration_calls=calibration,noise_records=records)
 Path(a.out).write_text(json.dumps(R,indent=2)+'\n');print(R['kind'],R['mode'],R['weights_exact'],R['fork_exact'],R['counts_exact'],R['eval_exact'],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--kind',choices=['tiny','original'],required=True);p.add_argument('--source',required=True);p.add_argument('--out',required=True);main(p.parse_args())
