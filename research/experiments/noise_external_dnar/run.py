import argparse,hashlib,json,sys,time,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'upstream'))
import numpy as np
import torch
import models,utils
from configs import base_config
from generate_data import create_dataloader
def measure(model,loader,algorithm):
 model.eval()
 with torch.no_grad():
  scores=utils.evaluate(model,loader,utils.METRICS[model.output_type])
  if algorithm=='mis':
   total=valid=maximal=0;size=0.
   for batch in loader:
    p,_=model(batch)
    for i,g in enumerate(batch.to_data_list()):
     b=(p[batch.batch==i]>0);e=g.edge_index;u,v=e;mask=u!=v;ok=not bool((b[u[mask]]&b[v[mask]]).any())
     cov=torch.zeros(g.num_nodes,dtype=torch.long);cov.index_add_(0,v[mask],b[u[mask]].long());mx=ok and bool((b|(cov>0)).all())
     total+=1;valid+=ok;maximal+=mx;size+=float(b.sum())/g.num_nodes
   scores.update(valid=valid/total,maximal=maximal/total,mean_size_fraction=size/total,n=total)
 return {k:float(v) for k,v in scores.items()}
def main(a):
 start=time.time();torch.set_default_dtype(torch.float64);torch.set_num_threads(a.threads);torch.set_num_interop_threads(1)
 np.random.seed(a.seed);torch.manual_seed(a.seed);config=base_config.read_config(str(ROOT/'upstream/configs'/f'{a.algorithm}.yaml'))
 # Exact official train config except optional explicitly named pilot override.
 if a.pilot:config.num_iterations=40;config.num_samples={'train':128,'val':32,'test':32};config.h=32
 model=models.Dnar(config);opt=torch.optim.AdamW(model.parameters(),lr=config.learning_rate,weight_decay=config.weight_decay)
 gen=torch.Generator(device='cpu').manual_seed(a.seed+30000);calls=0
 def inject(module,args):
  nonlocal calls
  if a.mode=='noise30' and model.training and args[3]!=-1:
   calls+=1;node,edge=args[:2];node=node+.3*torch.randn(node.shape,generator=gen,dtype=node.dtype);edge=edge+.3*torch.randn(edge.shape,generator=gen,dtype=edge.dtype)
   return (node,edge,*args[2:])
 hook=model.processor.states_bottleneck.register_forward_pre_hook(inject)
 initial=hashlib.sha256(b''.join(v.detach().numpy().tobytes() for v in model.state_dict().values())).hexdigest()
 train=create_dataloader(config,'train',a.seed,torch.device('cpu'));val=create_dataloader(config,'val',a.seed+1,torch.device('cpu'));test=create_dataloader(config,'test',a.seed+2,torch.device('cpu'))
 # Match underlying minibatch order across paired arms even though validation
 # iterators consume global RNG; upstream global RNG kept intact by noise hook.
 hist=[];steps=0;node_steps=edge_steps=0;loss_sum=0.;model.train()
 while steps<config.num_iterations:
  for batch in train:
   steps+=1;_,loss=model(batch,training_step=steps);assert torch.isfinite(loss)
   loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.);opt.step();opt.zero_grad()
   loss_sum+=float(loss.detach());node_steps+=batch.num_nodes*(batch.node_fts.shape[1]-1);edge_steps+=batch.edge_index.shape[1]*(batch.node_fts.shape[1]-1)
   if steps==1 or steps%250==1 or steps==config.num_iterations:
    v=measure(model,val,a.algorithm);hist.append(dict(step=steps,val=v,mean_loss=loss_sum/steps));model.train();print(a.algorithm,a.mode,a.seed,steps,v,flush=True)
   if steps>=config.num_iterations:break
 out=measure(model,test,a.algorithm);r=dict(config=vars(config),algorithm=a.algorithm,seed=a.seed,mode=a.mode,pilot=a.pilot,initial_hash=initial,steps=steps,noise_calls=calls,node_steps=node_steps,edge_steps=edge_steps,eval=out,history=hist,seconds=time.time()-start,versions={'torch':torch.__version__,'numpy':np.__version__})
 p=Path(a.out);p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(r,indent=2)+'\n');print('FINAL',a.algorithm,a.mode,a.seed,out,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--algorithm',choices=['bfs','mis'],required=True);p.add_argument('--mode',choices=['fixed','noise30'],required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--threads',type=int,default=5);p.add_argument('--pilot',action='store_true');p.add_argument('--out',required=True);main(p.parse_args())
