import json,time,math,torch,numpy as np
from pathlib import Path
import run as r
old=r.r;HERE=Path(__file__).resolve().parent
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
@torch.no_grad()
def run(m,ids,f,p,mode,trace=False):
 T=int(math.log2(p));out=[];start=time.perf_counter();bs=min(16,4096//len(f[0]))
 for j in range(0,len(ids),bs):
  x=torch.from_numpy(old.xbits(ids[j:j+bs],f[j:j+bs]));keybits=x[...,:old.K];keys=m.key(keybits);h=m.e(x);pred=[]
  if trace:pred.append(m.logits(h,keys).argmax(-1).numpy())
  for t in range(T):
   pay=m.write(m.block(h,keys))
   if mode=='rms1':pay=pay/pay.square().mean(-1,keepdim=True).sqrt().clamp_min(1e-12)
   elif mode=='sign':pay=torch.where(pay>=0,1.,-1.)
   inp=torch.cat((keybits,pay),dim=-1);h=(m.e if m.variant=='tied' else m.loop_e)(inp)
   if trace:pred.append(m.logits(h,keys).argmax(-1).numpy())
  out.append(np.stack(pred,1) if trace else m.logits(h,keys).argmax(-1).numpy())
 return np.concatenate(out),time.perf_counter()-start
def metric(a,y):
 g=a==y;return dict(n=len(y),whole=int(g.all(1).sum()),nodes=int(g.sum()),total_nodes=int(g.size))
def stage(a,f):
 truth=f.copy();s=[]
 for t in range(a.shape[1]):
  s.append(metric(a[:,t],truth));truth=np.take_along_axis(truth,truth,axis=1)
 return s
res={};raw={}
for name in ('tied-43','untied-43'):
 m=r.Model(name.split('-')[0]);m.load_state_dict(torch.load(HERE/name/'final.pt',weights_only=True)['model']);m.eval();z=np.load(HERE/name/'ood.npz');modelres={}
 for mode in ('native','rms1','sign'):
  rr={}
  for n,p in [(64,16),(64,32),(128,64),(256,64),(256,128)]:
   for kind in ('cycle','random'):
    key=f'{n}-{p}-{kind}';ids,f,y=[z[key+'_'+k] for k in ('ids','f','y')];assert np.array_equal(y,old.powjump(f,p))
    tr,t=run(m,ids,f,p,mode,trace=True);a=tr[:,-1]
    if mode=='native':assert np.array_equal(a,z[key+'_pred'])
    rr[key]=dict(**metric(a,y),stages=stage(tr,f),wall_s=t,native_block_ticks=len(ids)*n*int(math.log2(p)),postwrite_payload_coordinates=len(ids)*n*int(math.log2(p))*old.K,extra_transform=mode!='native')
    raw[f'{name}-{mode}-{key}_trace']=tr
   key=f'{n}-{p}-cf';ids,f,g,y,yy=[z[key+'_'+k] for k in ('ids','f','g','y','yy')];assert np.array_equal(y,old.powjump(f,p)) and np.array_equal(yy,old.powjump(g,p));a,t=run(m,ids,f,p,mode);b,tt=run(m,ids,g,p,mode)
   if mode=='native':assert np.array_equal(a,z[key+'_a']) and np.array_equal(b,z[key+'_b'])
   aa=(a==y).all(1);bb=(b==yy).all(1);rr[key]=dict(n=len(y),both=int((aa&bb).sum()),first=int(aa.sum()),second=int(bb.sum()),wall_s=t+tt)
   raw[f'{name}-{mode}-{key}_a']=a;raw[f'{name}-{mode}-{key}_b']=b
  gate=rr['256-128-cycle']['whole']>=.95*128 and rr['256-128-random']['whole']>=.95*128 and rr['256-128-cf']['both']>=.95*rr['256-128-cf']['n']
  if gate:
   n,p=1024,256
   for kind in ('cycle','random'):
    key=f'{n}-{p}-{kind}';ids,f,y=old.bank(n,p,kind,128,9910111+1000*(kind=='random'));a,t=run(m,ids,f,p,mode);rr[key]=dict(**metric(a,y),wall_s=t);raw[f'{name}-{mode}-{key}_ids']=ids;raw[f'{name}-{mode}-{key}_f']=f;raw[f'{name}-{mode}-{key}_y']=y;raw[f'{name}-{mode}-{key}_a']=a
   ids,f,g,y,yy=old.cfb(1024,256,128,9919021);a,t=run(m,ids,f,256,mode);b,tt=run(m,ids,g,256,mode);aa=(a==y).all(1);bb=(b==yy).all(1);rr['1024-256-cf']=dict(n=len(y),both=int((aa&bb).sum()),first=int(aa.sum()),second=int(bb.sum()),wall_s=t+tt)
   for k,v in [('ids',ids),('f',f),('g',g),('y',y),('yy',yy),('a',a),('b',b)]:raw[f'{name}-{mode}-1024-256-cf_'+k]=v
  modelres[mode]=dict(gate=gate,banks=rr)
  print(name,mode,gate,[(k,v.get('whole',v.get('both'))) for k,v in rr.items()],flush=True)
 res[name]=modelres
 (HERE/'canonical.json').write_text(json.dumps(res,indent=2)+'\n');np.savez_compressed(HERE/'canonical_raw.npz',**raw)
