from pathlib import Path
import numpy as np,json,gzip
P=Path(__file__).resolve().parent;S=P.parent/'consequence_council_20261203/compiled_reward';r=(S/'run.py').read_text()
r=r.replace("choices=['raw','compiled','frozen']","choices=['mean_loo','max_loo','compiled','frozen']")
r=r.replace("a.add_argument('--out',type=Path,required=True);args=a.parse_args()","a.add_argument('--out',type=Path,required=True);a.add_argument('--lr-scale',type=float,default=1);args=a.parse_args();net.LR*=args.lr_scale")
old="rr=raw.reshape(B,G);cc=compiled.reshape(B,G);ascore=rr if args.mode=='raw' else cc;std=ascore.std(1,keepdims=True);adv=((ascore-ascore.mean(1,keepdims=True))/(std+1e-8)).astype(np.float32).ravel();valid=acts>=0;use=valid&(adv[:,None]!=0);ss=states[use].reshape(-1,64).astype(np.float32);ac=acts[use];ww=np.broadcast_to(adv[:,None],acts.shape)[use];back=0"
new="""rr=raw.reshape(B,G);cc=compiled.reshape(B,G);std=cc.std(1,keepdims=True)
   if args.mode=='mean_loo':adv=cc-(cc.sum(1,keepdims=True)-cc)/(G-1)
   elif args.mode=='max_loo':
    leave=np.stack([np.max(np.delete(cc,i,axis=1),axis=1) for i in range(G)],axis=1)
    adv=cc.max(1,keepdims=True)-leave
   else:adv=(cc-cc.mean(1,keepdims=True))/(std+1e-8)
   adv=adv.astype(np.float32).ravel();valid=acts>=0;use=valid&(adv[:,None]!=0);ss=states[use].reshape(-1,64).astype(np.float32);ac=acts[use];ww=np.broadcast_to(adv[:,None],acts.shape)[use];back=0"""
assert old in r;r=r.replace(old,new).replace("result=dict(mode=args.mode,","result=dict(mode=args.mode,lr_scale=args.lr_scale,")
(P/'run.py').write_text(r)
d=dict(np.load(S/'data.npz'))
used={x.tobytes() for x in np.concatenate([d['train'].reshape(-1,8,8),d['test']])}
for f in [P.parent/'alphacnot_deep_20261203/larger/8-raw.json.gz',P.parent/'consequence_circuit/fresh.json.gz',P.parent/'consequence_circuit/confirm.json']:
 a=json.load(gzip.open(f,'rt') if f.suffix=='.gz' else f.open())
 used|={np.asarray(x,np.uint8).tobytes() for x in a['gold']}
rng=np.random.default_rng(800416);out=[]
while len(out)<200:
 x=rng.integers(2,size=(8,8),dtype=np.uint8);z=x.copy()
 for j in range(8):
  a=np.flatnonzero(z[j:,j])
  if not len(a):break
  k=j+a[0];z[[k,j]]=z[[j,k]]
  for i in range(j+1,8):
   if z[i,j]:z[i]^=z[j]
 else:
  if x.tobytes() not in used:out.append(x);used.add(x.tobytes())
d['test']=np.stack(out);np.savez_compressed(P/'data.npz',**d)
