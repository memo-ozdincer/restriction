import argparse,copy,hashlib,importlib.util,json,math,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
HERE=Path(__file__).resolve().parent;BASE=HERE.parent/'latent_pilot'
spec=importlib.util.spec_from_file_location('pointerbase',BASE/'run.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
K,W,B=r.K,r.W,r.B;UPDATES=6000
class Model(r.Model):
 def __init__(self,arch):
  # Preserve old initial tensor draw/order for exact paired baseline input, block, readout.
  super().__init__('static-key')
  self.variant=arch
  self.write=nn.Linear(W,K)
  if arch=='untied':
   self.loop_e=copy.deepcopy(self.e) # same starting tensor, not an extra initialization difference
 def forward(self,x,T,trace=False):
  keybits=x[...,:K];keys=self.key(keybits);h=self.e(x);out=[]
  if trace:out.append(self.logits(h,keys))
  for t in range(T):
   h=self.block(h,keys)
   payload=self.write(h)
   inp=torch.cat((keybits,payload),dim=-1)
   h=(self.e if self.variant=='tied' else self.loop_e)(inp)
   if trace:out.append(self.logits(h,keys))
  return torch.stack(out,1) if trace else self.logits(h,keys)
def metric(a,y):
 ok=a==y;return dict(n=len(y),whole=int(ok.all(1).sum()),node=int(ok.sum()),nodes=int(ok.size),nonpermutation=int(sum(len(np.unique(z))!=len(z) for z in a)))
def trace_metric(trace,f):
 out=[];truth=f.copy();prev=None;prevtruth=None
 for t in range(trace.shape[1]):
  a=trace[:,t];g=a==truth;o=metric(a,truth)
  if prev is not None:
   both=prev&np.take_along_axis(prev,prevtruth,axis=1);o.update(prev_whole_exact=int(prev.all(1).sum()),prev_whole_exact_now_wrong=int((prev.all(1)&~g.all(1)).sum()),wrong_nodes_both_prev_correct=int((~g&both).sum()))
  out.append(o);prev=g;prevtruth=truth;truth=np.take_along_axis(truth,truth,axis=1)
 return out
@torch.no_grad()
def evaluate_scale(m,raw):
 out={};banks=[]
 for n,p in [(32,16),(64,16),(64,32),(128,64),(256,64),(256,128)]:
  for kind in ('cycle','random'):
   key=f'{n}-{p}-{kind}';ids,f,y=r.bank(n,p,kind,128,971101+100*n+p+1000*(kind=='random'))
   a=r.pred(m,ids,f,p,torch.device('cpu'),bs=min(16,4096//n));out[key]=metric(a,y);raw[key+'_ids']=ids;raw[key+'_f']=f;raw[key+'_y']=y;raw[key+'_pred']=a
   if kind=='cycle':
    tr=r.pred(m,ids,f,p,torch.device('cpu'),bs=min(16,4096//n),trace=True);assert np.array_equal(a,tr[:,-1]);out[key]['trace']=trace_metric(tr,f);raw[key+'_trace']=tr
  ids,f,g,y,yy=r.cfb(n,p,128,974001+100*n+p)
  a=r.pred(m,ids,f,p,torch.device('cpu'),bs=min(16,4096//n));b=r.pred(m,ids,g,p,torch.device('cpu'),bs=min(16,4096//n));aa=(a==y).all(1);bb=(b==yy).all(1)
  key=f'{n}-{p}-cf';out[key]=dict(n=len(y),both=int((aa&bb).sum()),first=int(aa.sum()),second=int(bb.sum()))
  for k,v in [('ids',ids),('f',f),('g',g),('y',y),('yy',yy),('a',a),('b',b)]:raw[key+'_'+k]=v
 return out
def train(m,seed,out,steps):
 opt=torch.optim.AdamW(m.parameters(),lr=.001);z,cf=r.sets();exclude=set()
 for key,(ids,f,y) in z.items():exclude.update(r.digest(ids,f,int(key.split('-')[1])))
 for f in [cf[1],cf[2]]:exclude.update(r.digest(cf[0],f,8))
 rng=np.random.default_rng(18000+seed);train_hash=hashlib.sha256();losses=[];counts=[];start=time.time();work=calls=readout=nodes=0
 for u in range(steps):
  n=int(rng.choice((8,16)));p=int(rng.choice((1,2,4,8)));ids,f,y=r.gen(rng,B,n,p);hs=r.digest(ids,f,p)
  while set(hs)&exclude:ids,f,y=r.gen(rng,B,n,p);hs=r.digest(ids,f,p)
  train_hash.update(b''.join(hs));x=torch.from_numpy(r.xbits(ids,f));yy=torch.from_numpy(y);T=int(math.log2(p));logits=m(x,T)
  loss=F.cross_entropy(logits.reshape(-1,n),yy.flatten());opt.zero_grad(set_to_none=True);loss.backward();opt.step()
  losses.append(float(loss.detach()));counts.append(int((logits.detach().argmax(-1)==yy).all(1).sum()));work+=B*n*n*T;calls+=B*n*T;readout+=B*n*n;nodes+=B*n
  if (u+1)%1000==0:print('train',seed,m.variant,u+1,'loss',round(np.mean(losses[-100:]),4),'whole',round(np.mean(counts[-100:])/B,4),'elapsed',round(time.time()-start,1),flush=True)
 m.eval();raw={};res=r.evaluate(m,torch.device('cpu'),z,cf,raw);ok=r.qualify(res)
 report=dict(seed=seed,arch=m.variant,params=sum(p.numel() for p in m.parameters()),steps=steps,batch=B,examples=B*steps,logical_attention_pair_ticks=work,logical_node_ticks=calls,logical_encoder_node_calls=nodes+calls,logical_write_node_calls=calls,logical_decoder_pair_ticks=readout,training_identity_sha=train_hash.hexdigest(),runtime=time.time()-start,final_hash=r.sh(m),native=res,qualified=ok,torch=torch.__version__,train_objective='terminal-label CE, not RL',precision='fp32')
 print('qualified',seed,m.variant,ok,[(k,v.get('whole',v.get('both'))) for k,v in res.items()],flush=True)
 np.savez_compressed(out/'native.npz',**raw,train_loss=np.asarray(losses),train_whole=np.asarray(counts));torch.save({'model':m.state_dict(),'model_hash':r.sh(m)},out/'final.pt')
 if ok:
  raw={};ood=evaluate_scale(m,raw);report['ood']=ood
  q=ood['256-128-cycle']['whole']>=.95*128 and ood['256-128-random']['whole']>=.95*128 and ood['256-128-cf']['both']>=.95*ood['256-128-cf']['n'];report['ambitious_gate']=q
  if q:
   for kind in ('cycle','random'):
    ids,f,y=r.bank(1024,256,kind,128,9910111+1000*(kind=='random'));a=r.pred(m,ids,f,256,torch.device('cpu'),bs=2);key='1024-256-'+kind;ood[key]=metric(a,y)
    for k,v in [('ids',ids),('f',f),('y',y),('pred',a)]:raw[key+'_'+k]=v
   ids,f,g,y,yy=r.cfb(1024,256,128,9919021);a=r.pred(m,ids,f,256,torch.device('cpu'),bs=2);b=r.pred(m,ids,g,256,torch.device('cpu'),bs=2);aa=(a==y).all(1);bb=(b==yy).all(1);ood['1024-256-cf']=dict(n=len(y),both=int((aa&bb).sum()),first=int(aa.sum()),second=int(bb.sum()))
   for k,v in [('ids',ids),('f',f),('g',g),('y',y),('yy',yy),('a',a),('b',b)]:raw['1024-256-cf_'+k]=v
  np.savez_compressed(out/'ood.npz',**raw)
 (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
def main():
 a=argparse.ArgumentParser();a.add_argument('--seed',type=int,required=True);a.add_argument('--arch',choices=['tied','untied'],required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--steps',type=int,default=UPDATES);a=a.parse_args()
 torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.manual_seed(a.seed);np.random.seed(a.seed);m=Model(a.arch);a.out.mkdir(parents=True,exist_ok=True)
 # Base tensor init hash excluding new payload write (verifies same input/block/head starting values as old seed).
 (a.out/'initial_sha.txt').write_text(r.sh(m)+'\n')
 hh=hashlib.sha256()
 for k,v in sorted(m.state_dict().items()):
  if k.startswith(('write.','loop_e.')):continue
  hh.update(k.encode());hh.update(v.detach().contiguous().numpy().tobytes())
 (a.out/'initial_base_sha.txt').write_text(hh.hexdigest()+'\n')
 train(m,a.seed,a.out,a.steps)
if __name__=='__main__':main()
