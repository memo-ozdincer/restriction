import copy,gzip,hashlib,json,os,time,sys,platform
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np,torch
from torch.nn import functional as F
import base,soft_base as sb
ROOT=Path(__file__).resolve().parent
UPDATES=200; N=256; C=16; MODES=('ordinary','irrelevant','wait'); B=base.BATCH; G=base.G

def generator(rng,n,b,h,cut,L):
 # x and each edited map encoded with identical row order; independent labels from matrix lookup below.
 x=np.zeros((b,n+1,2*C+1),np.float32); maps=np.full((b,n),-1,int); pair=[];yt={}; edits={m:x.copy() for m in MODES};orders=[]
 for i in range(b):
  order=rng.choice(C,n,replace=False);orders.append(order);slots=rng.permutation(order);native=dict(zip(order,np.roll(order,-1)));bridge=order[cut];pred=order[cut-1]
  # choose two keys not consumed during relevant interval (training 1 or2); longer waits use ordinary control only, irrelevant map can change target legally.
  forbidden={order[(cut+t)%n] for t in range(L)};eligible=[q for q in order if q not in forbidden]; cand=eligible if len(eligible)>=2 else order
  q,r=rng.choice(cand,2,replace=False);
  d1=native.copy();d1[q],d1[r]=d1[r],d1[q];d2=native.copy();d2[pred],d2[bridge]=d2[bridge],d2[pred]
  assert d2[bridge]==bridge and sorted(d2.values())==sorted(native.values()) and sorted(d1.values())==sorted(native.values())
  for zz,d in [(x,native),(edits['ordinary'],native),(edits['irrelevant'],d1),(edits['wait'],d2)]:
   zz[i,0,order[0]]=1;zz[i,0,-1]=1
   for j,k in enumerate(slots,1):zz[i,j,k]=1;zz[i,j,C+d[k]]=1
 return x,edits,np.array(orders)

def trajectory(x,z,T,cut,L):
 def mapping(w):
  f=np.full((len(w),C),-1,int);f[np.arange(len(w))[:,None],w[:,1:,:C].argmax(-1)]=w[:,1:,C:2*C].argmax(-1);return f
 f=mapping(x);g=mapping(z);v=x[:,0,:C].argmax(-1);y=[]
 for t in range(T):v=(g if cut<=t<cut+L else f)[np.arange(len(x)),v];assert (v>=0).all();y.append(v.copy())
 a=np.stack(y,1)
 # independent oracle via dictionaries per example
 for i in range(len(x)):
  d={int(r[:C].argmax()):int(r[C:2*C].argmax()) for r in x[i,1:]};e={int(r[:C].argmax()):int(r[C:2*C].argmax()) for r in z[i,1:]};k=int(x[i,0,:C].argmax())
  for t in range(T):k=(e if cut<=t<cut+L else d)[k];assert k==a[i,t]
 return a

def forward(m,x,z,T,cut,L,all=False):
 e=m.enc(x);r=e[:,1:];q=e[:,:1];s=m.enc(z)[:,1:];outs=[]
 for t in range(T):
  rows=s if cut<=t<cut+L else r;q=m.block(q,torch.cat((q,rows),1))
  if all:outs.append(m.out(m.final(q[:,0])))
 return torch.stack(outs,1) if all else m.out(m.final(q[:,0]))

def loss_update(m,o,x,z,y,cut,L,T,u):
 xx=torch.from_numpy(np.repeat(x,G,0));zz=torch.from_numpy(np.repeat(z,G,0));yy=np.repeat(y[:,-1],G)
 logits=forward(m,xx,zz,T,cut,L);pp=logits.detach().softmax(-1).numpy();act=np.minimum((u[:,None]>np.cumsum(pp,axis=1)).sum(1),C-1);scores=(act==yy).astype('f').reshape(B,G);adv=(scores-scores.mean(1,keepdims=True)).reshape(-1)
 # Full trajectory audit before update; same cost all arms. No labels except terminal in loss.
 with torch.no_grad():pred=forward(m,torch.from_numpy(x),torch.from_numpy(z),T,cut,L,True).argmax(-1).numpy()
 loss=(F.cross_entropy(logits,torch.from_numpy(act),reduction='none')*torch.from_numpy(adv)).mean();o.zero_grad();loss.backward();norm=torch.nn.utils.clip_grad_norm_(m.parameters(),1.);o.step()
 return dict(wins=int(scores.sum()),mixed=int(((scores.sum(1)>0)&(scores.sum(1)<G)).sum()),nonzero=bool(float(norm)>1e-10),grad=float(norm),loss=float(loss.detach()),actions=act.reshape(B,G).tolist(),reward=scores.astype(int).tolist(),pred=pred.tolist(),truth=y.tolist())

@torch.no_grad()
def evaluate(m):
 out={};raw={}
 def bank(key,x,z,y,T,cut,L):
  ps=[]
  for ix in np.array_split(np.arange(len(x)),max(1,len(x)//32)):ps.append(forward(m,torch.from_numpy(x[ix]),torch.from_numpy(z[ix]),T,cut,L,True).argmax(-1).numpy())
  p=np.concatenate(ps);c=p==y;release=cut+L-1;scope=c[:,release] if release>=0 else np.ones(len(x),bool);suf=c[:,cut+L:].all(1)
  out[key]=dict(N=len(x),final=int(c[:,-1].sum()),whole=int(c.all(1).sum()),release=int(scope.sum()),suffix=int(suf.sum()),release_and_suffix=int((scope&suf).sum()),release_scope_indices=np.flatnonzero(scope).tolist(),suffix_indices=np.flatnonzero(suf).tolist(),per_tick=c.sum(0).tolist());raw[key]=dict(pred=p.tolist(),truth=y.tolist(),xkeys=x[:,0,:C].argmax(1).tolist(),rowkeys=x[:,1:,:C].argmax(2).tolist(),rowvals=x[:,1:,C:2*C].argmax(2).tolist(),editvals=z[:,1:,C:2*C].argmax(2).tolist())
 for L in (1,2):
  x,e,_=generator(np.random.default_rng(891710+L),8,N,4,1,L)
  for mode in MODES:
   y=trajectory(x,e[mode],4,1,L);bank(f'trainshape-{L}-{mode}',x,e[mode],y,4,1,L)
 for n in (8,16):
  for cut in (1,3):
   for L in (1,2,4,8,16):
    x,e,_=generator(np.random.default_rng(891710+n*10000+cut*100+L),n,N,4,cut,L);T=4+L;y=trajectory(x,e['wait'],T,cut,L);bank(f'long-{n}-{cut}-{L}-wait',x,e['wait'],y,T,cut,L)
    if L==n:
     v=trajectory(x,x,T,cut,L);assert np.array_equal(v[:,-1],y[:,-1]);bank(f'long-{n}-{cut}-{L}-cycle',x,x,v,T,cut,L)
 for n,h,kind in [(8,h,'random') for h in (1,2,3,4)]+[(16,h,'long') for h in (7,11,15)]:
  x,f,s,y=base.bank(n,h,kind,N);yy=trajectory(x,x,h,0,0);assert np.array_equal(yy[:,-1],y);bank(f'static-{n}-{h}-{kind}',x,x,yy,h,0,0)
 return out,raw

def worker(args):
 seed,mode=args;torch.set_num_threads(1);torch.set_num_interop_threads(1);start=time.time();m,o,_,_,_,rec=sb.load(seed,'hard');init=base.digest(m,o);assert init==rec['fork'];dr=np.random.default_rng(2841421+seed);ar=np.random.default_rng(2841421+seed+1000);dig=hashlib.sha256();adig=hashlib.sha256();ydig=hashlib.sha256();audit=[]
 if mode=='ordinary':initial,initialraw=evaluate(m)
 for j in range(UPDATES):
  L=int(dr.integers(1,3));x,e,orders=generator(dr,8,B,4,1,L);z=e[mode];y=trajectory(x,z,4,1,L)
  if mode=='irrelevant':assert np.array_equal(y,trajectory(x,x,4,1,L))
  if mode=='wait':assert np.all((y[:,1:1+L]==y[:,[0]]))
  u=ar.random(B*G);dig.update(x.tobytes()+bytes([L]));adig.update(u.tobytes());ydig.update(z.tobytes()+y.tobytes());d=loss_update(m,o,x,z,y,1,L,4,u);audit.append(dict(L=L,order=orders.tolist(),row_keys=x[:,1:,:C].argmax(2).tolist(),edited_values=z[:,1:,C:2*C].argmax(2).tolist(),**d))
 ev,raw=evaluate(m);out=dict(seed=seed,mode=mode,source=init,weights=base.digest(m),updates=UPDATES,attempts=UPDATES*B*G,block_ticks=UPDATES*B*G*4,attention_pair_ticks=UPDATES*B*G*4*9,extra_audit_ticks=UPDATES*B*4,digest=dig.hexdigest(),action_digest=adig.hexdigest(),edited_data_digest=ydig.hexdigest(),wins=sum(d['wins'] for d in audit),mixed=sum(d['mixed'] for d in audit),nonzero=sum(d['nonzero'] for d in audit),eval=ev,seconds=time.time()-start)
 path=ROOT/'out';path.mkdir(exist_ok=True);name=f'{seed}-{mode}';torch.save(m.state_dict(),path/(name+'.pt'));(path/(name+'.json')).write_text(json.dumps(out,indent=2));
 with gzip.GzipFile(path/(name+'-raw.json.gz'),'wb',mtime=0) as f:f.write(json.dumps(dict(train=audit,eval=raw),separators=(',',':')).encode())
 if mode=='ordinary':
  (path/(f'{seed}-initial.json')).write_text(json.dumps(initial,indent=2));
  with gzip.GzipFile(path/(f'{seed}-initial-raw.json.gz'),'wb',mtime=0) as f:f.write(json.dumps(initialraw,separators=(',',':')).encode())
 print(seed,mode,out['wins'],out['mixed'],out['seconds'],flush=True);return out

def main():
 ts=time.time();jobs=[(s,m) for s in (42,43,44) for m in MODES]
 with ProcessPoolExecutor(max_workers=9) as e:r=list(e.map(worker,jobs))
 for seed in (42,43,44):
  p=[v for v in r if v['seed']==seed]
  for k in ('source','digest','action_digest','attempts','block_ticks','attention_pair_ticks'):assert len(set(v[k] for v in p))==1,(seed,k)
 (ROOT/'summary.json').write_text(json.dumps(dict(wall_seconds=time.time()-ts,torch=torch.__version__,numpy=np.__version__,platform=platform.platform(),rows=r),indent=2))
if __name__=='__main__':main()
