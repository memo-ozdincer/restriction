"""Capture actual sampled training-rollout hidden states, actions and rewards."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import capacity as m
def main(a):
 old=json.loads(Path(a.source).read_text());ar=np.random.default_rng(old['seed']+20000);orig=m.forward;count=0;records=[]
 def wrap(w,x,ch,T,noise=None,cache=False):
  nonlocal count
  p,ca=orig(w,x,ch,T,noise,cache)
  if not cache:return p,ca
  count+=1
  u=ar.random(len(x));acts=(u[:,None]>np.cumsum(p,1)).sum(1).clip(0,p.shape[1]-1)
  if count in (1800,1801,2000,3000):
   # Read only first three actual rollout groups (24 replicas), no cherry-pick.
   B=24;xx=x[:B];y=np.argmax(xx[:,:,:2],axis=-1)
   for i in range(len(ch)-1,-1,-1):
    c,d=ch[i]
    if c>=0:y[:,i]=1-y[:,c]*y[:,d]
   hist=[]
   for t,(_,_,_,z,*_) in enumerate(ca[0]):
    eps=np.zeros_like(z[:B]) if noise is None else noise[t,:B];h=z[:B]+eps
    logits=h@w['out']+w['ob'];pp=np.exp(logits-logits.max(-1,keepdims=True));pp/=pp.sum(-1,keepdims=True)
    hist.append(dict(tick=t+1,clean_tanh=z[:B].tolist(),noise=eps.tolist(),hidden=h.tolist(),decoded=pp.argmax(-1).tolist()))
   records.append(dict(update=count,children=ch.tolist(),input=xx.tolist(),true_nodes=y.tolist(),action_uniform=u[:B].tolist(),action=acts[:B].tolist(),probabilities=p[:B].tolist(),reward=(acts[:B]==y[:,0]).astype(int).tolist(),trace=hist))
  return p,ca
 m.forward=wrap;temp=Path(a.out).with_suffix('.replay.json');m.run('nand',old['seed'],old['mode'],3000,1800,str(temp),2,False);r=json.loads(temp.read_text());assert old['weights']==r['weights'] and old['counts']==r['counts'] and old['fork']==r['fork']
 Path(a.out).write_text(json.dumps(dict(source_sha256=hashlib.sha256(Path(a.source).read_bytes()).hexdigest(),mode=old['mode'],seed=old['seed'],weights_exact=True,records=records),indent=2)+'\n')
 print('exact archived endpoint and actual rollouts captured',old['mode'],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--out',required=True);main(p.parse_args())
