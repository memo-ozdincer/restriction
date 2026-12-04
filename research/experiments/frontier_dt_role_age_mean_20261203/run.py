import argparse,sys,json,hashlib,time
from pathlib import Path
import numpy as np
import torch
ap=argparse.ArgumentParser();ap.add_argument('--mode',choices=('published','ordinary','progressive'),required=True);ap.add_argument('--source',type=Path,required=True);ap.add_argument('--w2',type=Path,required=True);ap.add_argument('--prior',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--threads',type=int,required=True);a=ap.parse_args();a.out.mkdir(exist_ok=False)
sys.path.insert(0,str(a.source))
from vendor.dt_net_1d import dt_net_recall_1d
from vendor.easy_to_hard_data import PrefixSumDataset
torch.set_num_threads(a.threads);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.set_float32_matmul_precision('highest');torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
net=dt_net_recall_1d(400 if a.mode=='published' else 64).eval()
if a.mode=='published':
 cp=torch.load(a.source/'model_best.pth',map_location='cpu',weights_only=True);w={k.removeprefix('module.'):v for k,v in cp['net'].items()}
else:w=torch.load(a.w2/f'results/{a.mode}/final.pth',map_location='cpu',weights_only=True)
net.load_state_dict(w,strict=True);assert net.recall and all(x.dtype==torch.float32 for x in net.parameters())
st=time.monotonic();total=dict(recurrent=0,head=0,projection=0)
def digest(*xs):return hashlib.sha256(b''.join(x.detach().cpu().numpy().tobytes() for x in xs)).hexdigest()
def recur(x,h):total['recurrent']+=len(x)*x.size(2);return net.recur_block(torch.cat([h,x],dim=1))
def proj(x):total['projection']+=len(x)*x.size(2);return net.projection(x)
def pred(h):total['head']+=len(h)*h.size(2);return net.head(h).argmax(1)
def targets(x):return torch.from_numpy(np.bitwise_xor.accumulate((x[:,0].numpy()>0).astype(np.int64),axis=1))
def role(W):
 return torch.tensor([i if i<5 else 5+(W-1-i) if W-1-i<5 else 10 for i in range(W)])
def states(x,ages):
 h=proj(x);out={}
 for t in range(1,max(ages)+1):
  h=recur(x,h)
  if t in ages:out[t]=h.clone()
 return out
def trace(x,h,y,T):
 h=h.clone();er=[(pred(h)!=y).numpy()]
 for _ in range(T):h=recur(x,h);er.append((pred(h)!=y).numpy())
 return np.stack(er,1)
def rms(x):return float(x.square().mean().sqrt())
def cosine(v,w):
 x=v.flatten().double();y=w.flatten().double();return float(torch.dot(x,y)/(x.norm()*y.norm()).clamp_min(1e-30))
ds=PrefixSumDataset(str(a.source/'data'),num_bits=32,download=False);tr,val=torch.utils.data.random_split(ds,[int(.8*len(ds)),len(ds)-int(.8*len(ds))],generator=torch.Generator().manual_seed(42));ids=torch.tensor([tr.indices[k] for k in torch.randperm(len(tr),generator=torch.Generator().manual_seed(88121))[:64]])
assert not set(ids.tolist())&set(val.indices)
fitraw={};fitmeta={};fit={}
with torch.inference_mode():
 X=ds.inputs[ids];hh=states(X,[16,64,128]);roles=role(32)
 rng=torch.Generator().manual_seed(87331)
 for late in (64,128):
  old,new=hh[16],hh[late];D=new-old
  vm=[];rs=[];rsc=[];rsup=[];rsupc=[];rand=[];half=[];rolecount=[]
  for r in range(11):
   ix=roles==r;o=old[:,:,ix];n=new[:,:,ix];d=D[:,:,ix];delta=d.mean((0,2));vm.append(delta);rolecount.append(int(ix.sum())*len(X))
   rs.append(rms(o)/max(rms(n),1e-30));rsc.append(rms(o)/max(rms(n-delta[None,:,None]),1e-30))
   rsup.append(rms(n)/max(rms(o),1e-30));rsupc.append(rms(n)/max(rms(o+delta[None,:,None]),1e-30))
   z=torch.randn(delta.shape,generator=rng);rand.append(z*(delta.norm()/z.norm().clamp_min(1e-30)))
   half.append(cosine(d[:32].mean((0,2)),d[32:].mean((0,2))))
  vm=torch.stack(vm);rand=torch.stack(rand);globaldelta=D.mean((0,2))
  # Paired drift covariance before/after role-centering (not a semantic-axis claim).
  flat=D.permute(0,2,1).reshape(-1,D.size(1)).double();cen=(D-vm[roles].T[None,:,:]).permute(0,2,1).reshape_as(flat).double()
  def spec(z):
   e=torch.linalg.eigvalsh(z.T@z).clamp_min(0).flip(0);return [float(e[:k].sum()/e.sum().clamp_min(1e-30)) for k in (1,4,16)]
  fit[late]=dict(delta=vm,random=rand,globaldelta=globaldelta,down=torch.tensor(rs),downcorr=torch.tensor(rsc),up=torch.tensor(rsup),upcorr=torch.tensor(rsupc))
  fitmeta[str(late)]=dict(role_counts=rolecount,half_cosine=half,uncentered_top_energy=spec(flat),rolecentered_top_energy=spec(cen),relative_mean_ratio=float((D-cen.float().reshape(len(X),32,-1).permute(0,2,1)).norm()/D.norm().clamp_min(1e-30)),rms16=rms(old),rmslate=rms(new))
  for k,v in fit[late].items():fitraw[f'age{late}_{k}']=v.numpy()
 fitraw['train_ids']=ids.numpy();np.savez_compressed(a.out/'fit.npz',**fitraw);(a.out/'fit_meta.json').write_text(json.dumps(dict(train_ids=ids.tolist(),meta=fitmeta,train_hash=digest(X,ids),weight_hash=digest(*net.state_dict().values())),indent=2))
 print('fit fixed',a.mode,fitmeta,flush=True)
 arms=('raw','translation','norm','translation_norm','feature_center','random','wrong_sign')
 def corrected(h,age,up=False):
  f=fit[64 if age==64 else 128];rr=role(h.size(2));sgn=1 if up else -1
  delta=sgn*f['delta'][rr].T[None,:,:];ran=sgn*f['random'][rr].T[None,:,:];g=sgn*f['globaldelta'][None,:,None]
  z=h+delta;ratio=f['up' if up else 'down'][rr][None,None,:];rc=f['upcorr' if up else 'downcorr'][rr][None,None,:]
  return dict(raw=h,translation=z,norm=h*ratio,translation_norm=z*rc,feature_center=h+g,random=h+ran,wrong_sign=h-delta)
 prior=np.load(a.prior/f'{a.mode}/raw.npz');raw={};rows=[]
 for W in (128,512):
  key=f'w{W}'
  if key+'_ids' not in prior:continue
  X=torch.from_numpy(prior[key+'_input_bits'].astype('f')).unsqueeze(1)-.5;Y=torch.from_numpy(prior[key+'_target']);assert torch.equal(targets(X),Y)
  ages=(64,128) if W==128 else (512,)
  hs=states(X,list(ages));raw[key+'_ids']=prior[key+'_ids'];raw[key+'_input_bits']=prior[key+'_input_bits'];raw[key+'_target']=Y.numpy()
  for age in ages:
   zz=corrected(hs[age],age)
   for arm in arms:
    h=zz[arm];no=trace(X,h,Y,W);raw[f'{key}_a{age}_{arm}_noop']=no
    if arm=='raw':assert np.array_equal(no,prior[key+'_original_errors'][:,age:age+W+1]),(a.mode,W,age,'no-op')
    for j in (W//8,W//2,7*W//8):
     x=X.clone();x[:,:,j]*=-1;y=targets(x);er=trace(x,h,y,W);raw[f'{key}_a{age}_j{j}_{arm}_edit']=er
     if arm=='raw':assert np.array_equal(er,prior[f'{key}_j{j}_a{age}_carry_errors']),(a.mode,W,age,j,'edit')
     base=~prior[key+'_original_errors'][:,age:age+W+1].any((1,2));reset=~prior[f'{key}_j{j}_reset_errors'][:,W].any(1);qual=base&reset
     def persist(x):
      e=x.any(2);return np.where(e[:,-1],W+1,np.maximum(0,np.where(e,np.arange(W+1)[None,:],-1).max(1)+1))
     q=~er[:,-1].any(1);nq=~no[:,-1].any(1);stable=~no.any((1,2));pc=persist(er)
     rec=dict(W=W,age=age,j=j,arm=arm,qual=int(qual.sum()),ids=raw[key+'_ids'][qual].tolist(),carry_final=int(q[qual].sum()),noop_final=int(nq[qual].sum()),noop_stable=int(stable[qual].sum()),prefix_fail=int(er[qual,:,:j].any((1,2)).sum()),persistent=pc[qual].tolist(),state_delta_rms=rms(h-hs[age]))
     rows.append(rec);print(a.mode,W,age,j,arm,rec['qual'],rec['carry_final'],rec['noop_final'],flush=True)
 # Native transplant: recipient original context fixed; separate donor-conditioned suffix and original suffix.
 trans=[];X=torch.from_numpy(prior['w128_input_bits'][:8].astype('f')).unsqueeze(1)-.5;W=128
 for si in (0,1):
  x=X.clone()
  if si:x[:,:,80]*=-1
  y=targets(x);own=states(x,[128])[128]
  for semantic in ('equal','opposite'):
   xd=x.clone();xd[:,:,16]*=-1
   if semantic=='equal':xd[:,:,32]*=-1
   yd=targets(xd);assert torch.equal(yd[:,64:],y[:,64:] if semantic=='equal' else 1-y[:,64:])
   dh=states(xd,[16,128])
   for arm,donor in [('same_age',dh[128]),*corrected(dh[16],128,up=True).items()]:
    h=own.clone();h[:,:,:64]=donor[:,:,:64];er=trace(x,h,yd,W);rx=er if semantic=='equal' else er.copy()
    if semantic=='opposite':rx[:,:,64:]=~rx[:,:,64:]
    raw[f'trans_s{si}_{semantic}_{arm}_donor_errors']=er
    rec=dict(suffix=si,semantic=semantic,arm=arm,donor_final=int((~er[:,-1,64:].any(1)).sum()),recipient_final=int((~rx[:,-1,64:].any(1)).sum()))
    trans.append(rec);print('trans',a.mode,rec,flush=True)
  no=trace(x,own,y,W);raw[f'trans_s{si}_whole_noop']=no
 np.savez_compressed(a.out/'raw.npz',**raw);(a.out/'summary.json').write_text(json.dumps(dict(mode=a.mode,fit_meta=fitmeta,rows=rows,transport=trans,work=total,wall=time.monotonic()-st),indent=2))
