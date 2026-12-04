import sys,os,argparse,time,json,hashlib
from pathlib import Path
import numpy as np
import torch
p=argparse.ArgumentParser();p.add_argument('--mode',choices=('published','ordinary','progressive'),required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--w2',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--threads',type=int,required=True);a=p.parse_args()
sys.path.insert(0,str(a.source))
from vendor.dt_net_1d import dt_net_recall_1d
from vendor.easy_to_hard_data import PrefixSumDataset
torch.set_num_threads(a.threads);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.set_float32_matmul_precision('highest');torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
a.out.mkdir(exist_ok=False);excluded=json.load(open(Path(__file__).parent/'excluded.json'))
net=dt_net_recall_1d(400 if a.mode=='published' else 64).eval()
if a.mode=='published':
 cp=torch.load(a.source/'model_best.pth',map_location='cpu',weights_only=True);w={k.removeprefix('module.'):v for k,v in cp['net'].items()}
else:w=torch.load(a.w2/f'results/{a.mode}/final.pth',map_location='cpu',weights_only=True)
net.load_state_dict(w,strict=True);assert net.recall and all(x.dtype==torch.float32 for x in net.parameters())
def digest(*xs):return hashlib.sha256(b''.join(x.detach().cpu().numpy().tobytes() for x in xs)).hexdigest()
def data(width,count):
 ds=PrefixSumDataset(str(a.source/'data'),num_bits=width,download=False)
 assert np.array_equal(ds.targets.numpy(),np.bitwise_xor.accumulate((ds.inputs[:,0].numpy()>0).astype(np.int64),axis=1))
 if width==32:
  _,va=torch.utils.data.random_split(ds,[int(.8*len(ds)),len(ds)-int(.8*len(ds))],generator=torch.Generator().manual_seed(42));pool=torch.tensor(va.indices)
 else:pool=torch.arange(len(ds))
 pp=pool[torch.randperm(len(pool),generator=torch.Generator().manual_seed(24610+width))];ids=torch.tensor([int(x) for x in pp if int(x) not in set(excluded.get(str(width),[]))][:count]);assert len(ids)==count
 return ds.inputs[ids],ds.targets[ids],ids
def recur(x,h):return net.recur_block(torch.cat([h,x],dim=1))
def error(h,y):return (net.head(h).argmax(1)!=y).cpu().numpy()
total=dict(recurrent=0,head=0,projection=0)
def traj(x,y,start,T,ages=()):
 h=net.projection(x) if start is None else start.clone();total['projection']+=len(x)*x.size(2) if start is None else 0
 errors=[error(h,y)];states={}
 for t in range(1,T+1):
  h=recur(x,h);errors.append(error(h,y))
  if t in ages:states[t]=h.clone()
 total['recurrent']+=len(x)*x.size(2)*T;total['head']+=len(x)*x.size(2)*(T+1)
 return np.stack(errors,1),states
def bank(width,count,raw,rec):
 X,Y,ids=data(width,count);ages=[width//8,width//2,width];positions=[width//8,width//2,7*width//8]
 prefix=f'w{width}';raw[prefix+'_input_bits']=(X[:,0]>0).numpy();raw[prefix+'_target']=Y.numpy();raw[prefix+'_ids']=ids.numpy()
 orig,states=traj(X,Y,None,2*width,ages)
 raw[prefix+'_original_errors']=orig
 # manual exact vendor path check once using real inputs and edited input
 for xx in (X[:2],X[:2].clone()):
  if xx.data_ptr()!=X.data_ptr():xx[:,:,positions[0]]*=-1
  h=net.projection(xx);r=[]
  for _ in range(3):h=recur(xx,h);r.append(net.head(h))
  vv=net(xx,iters_to_do=3);assert torch.equal(torch.stack(r,1),vv),(torch.stack(r,1)-vv).abs().max()
 rows=[]
 for j in positions:
  xp=X.clone();xp[:,:,j]*=-1
  yp=torch.from_numpy(np.bitwise_xor.accumulate((xp[:,0].numpy()>0).astype(np.int64),axis=1));assert torch.equal(yp[:,:j],Y[:,:j]) and torch.equal(yp[:,j:],1-Y[:,j:])
  reset,_=traj(xp,yp,None,2*width);raw[f'{prefix}_j{j}_target']=yp.numpy();raw[f'{prefix}_j{j}_reset_errors']=reset
  for age in ages:
   carry,_=traj(xp,yp,states[age],width);raw[f'{prefix}_j{j}_a{age}_carry_errors']=carry
   clean=~orig[:,age:age+width+1].any(2);pre=clean[:,0];noop=clean.all(1);r=~reset[:,:width+1].any(2);c=~carry.any(2);qual=pre&noop&r[:,-1]
   def firstp(z):
    return np.where(z[:,-1],np.maximum(0,np.where(~z,np.arange(z.shape[1])[None,:],-1).max(1)+1),width+1)
   pc=firstp(c);pr=firstp(r)
   rr=dict(j=j,age=age,pre=int(pre.sum()),noop_stable=int(noop.sum()),reset_final=int(r[:,-1].sum()),carry_final=int(c[:,-1].sum()),qualified=int(qual.sum()),carry_qual_final=int(c[qual,-1].sum()),carry_qual_persistent_median=float(np.median(pc[qual])) if qual.any() else None,reset_qual_persistent_median=float(np.median(pr[qual])) if qual.any() else None,qualified_ids=ids[qual].tolist(),carry_persistent=pc.tolist(),reset_persistent=pr.tolist(),carry_total_matched_final=int(c[:,-1].sum()),reset_total_matched_final=int((~reset[:,age+width].any(1)).sum()))
   rows.append(rr);print(a.mode,width,j,age,rr['qualified'],rr['carry_qual_final'],rr['carry_qual_persistent_median'],rr['reset_qual_persistent_median'],flush=True)
 rec[str(width)]=dict(N=count,ids=ids.tolist(),bank_hash=digest(X,Y,ids),ages=ages,positions=positions,rows=rows)
st=time.monotonic();raw={};rec={}
with torch.inference_mode():
 x,y,ids=data(32,32);er,_=traj(x,y,None,30);n=int((~er[:,-1].any(1)).sum());raw['native_errors']=er;raw['native_ids']=ids.numpy()
 print(a.mode,'native',n,'/32',flush=True)
 for W,N in [(128,16)]+([] if a.mode=='published' else [(512,8)]):bank(W,N,raw,rec)
 result=dict(mode=a.mode,native_correct=n,native_qualifies=n>=29,weight_hash=digest(*net.state_dict().values()),params=sum(x.numel() for x in net.parameters()),torch=torch.__version__,threads=a.threads,compute=total,wall=time.monotonic()-st,panels=rec)
 np.savez_compressed(a.out/'raw.npz',**raw);(a.out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
