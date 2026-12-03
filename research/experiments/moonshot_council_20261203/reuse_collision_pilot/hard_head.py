import sys,json,subprocess,struct,time,hashlib
from pathlib import Path
import numpy as np,torch
ROOT=Path(__file__).parent;L=ROOT.parent/'latent_pilot'
sys.path.insert(0,str(L));import run as orig
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
p=None
def assign(x):
 n=len(x)
 if n==0:return np.array([],int),0.
 p.stdin.write(struct.pack('<I',n)+x.astype('<f4').tobytes());p.stdin.flush();z=p.stdout.read(4*n+8);assert len(z)==4*n+8
 return np.frombuffer(z[:4*n],dtype='<i4').copy(),struct.unpack('<d',z[4*n:])[0]
def greedy_margin(x):
 n=len(x);out=np.full(n,-1,int);r=np.arange(n);c=np.arange(n)
 while len(r):
  xx=x[np.ix_(r,c)];i=np.argmax(xx,1)
  if len(c)==1:j=0
  else:
   v=np.partition(xx,-2,axis=1)[:,-2:];j=int((v[:,-1]-v[:,-2]).argmax())
  out[r[j]]=c[i[j]];r=np.delete(r,j);c=np.delete(c,i[j])
 return out
def decode(z,mode):
 n=len(z);a=z.argmax(-1);cnt=np.bincount(a,minlength=n);free=cnt[a]!=1;rows=np.flatnonzero(free);cols=np.flatnonzero(cnt!=1);assert len(rows)==len(cols)
 if mode=='global':b,t=assign(z);return b,dict(size=n,time=t)
 if mode=='native':return a,dict(size=0,time=0.)
 out=a.copy();x=z[np.ix_(rows,cols)];t0=time.perf_counter()
 if mode=='residual':bb,_=assign(x)
 else:bb=greedy_margin(x)
 out[rows]=cols[bb];dt=time.perf_counter()-t0
 assert len(np.unique(out))==n
 return out,dict(size=len(rows),time=dt,rows=rows.tolist(),cols=cols.tolist())
def logits(m,ids,f,T):
 with torch.no_grad():return m(torch.from_numpy(orig.xbits(ids[None],f[None])),T).numpy()[0]
def target(f,p):return orig.powjump(f[None],p)[0]
def check(y,f,p):
 u=f.copy()
 for _ in range(p-1):u=f[u]
 assert np.array_equal(y,u)

import math
def step(m,h,keys,head):
 b,n,d=h.shape;aa=m.block.n1(h);kk=m.block.nk(keys)
 def spl(x):return x.reshape(b,n,4,d//4).transpose(1,2)
 q,k,v=spl(m.block.q(aa)),spl(m.block.k(kk)),spl(m.block.v(aa))
 score=q@k.transpose(-1,-2)/(d//4)**.5
 att=score.softmax(-1)@v;idx=score[:,head].argmax(-1);att[:,head]=v[:,head].gather(1,idx[...,None].expand(-1,-1,d//4))
 h=h+m.block.o(att.transpose(1,2).reshape(b,n,d));return h+m.block.ff(m.block.n2(h)),idx
@torch.no_grad()
def hard(m,ids,f,T,head):
 x=torch.from_numpy(orig.xbits(ids[None],f[None]));h=m.e(x);keys=m.key(x[...,:10]);inds=[]
 for _ in range(T):
  h,i=step(m,h,keys,head);inds.append(i[0].numpy())
 return m.logits(h,keys).numpy()[0].argmax(-1),inds
@torch.no_grad()
def learned_address(m,ids,query,head):
 x=torch.from_numpy(orig.xbits(ids[None],query[None]));h=m.e(x);keys=m.key(x[...,:10]);n=len(ids);d=h.shape[-1]//4
 q=m.block.q(m.block.n1(h)).reshape(1,n,4,d)[0,:,head];k=m.block.k(m.block.nk(keys)).reshape(1,n,4,d)[0,:,head]
 return ((q@k.T)/d**.5).argmax(-1).numpy()
raw={};out=[];rng=np.random.default_rng(78821)
for name,head in [('static-key-42',1),('static-key-43',3)]:
 m=orig.Model('static-key');m.load_state_dict(torch.load(L/name/'final.pt',weights_only=True)['model']);m.eval();z=np.load(L/name/'refresh_scale.npz');rr=[]
 for kind in ('cycle','rewired','random'):
  pre='1024-256-'+kind+'_'
  for i,(ids,f) in enumerate(zip(z[pre+'ids'][:16],z[pre+'f'][:16])):
   y=target(f,256);y2=target(f,2);a,h=hard(m,ids,f,1,head);assert np.array_equal(h[0],f)
   b,_=hard(m,ids,f,8,head);g=f.copy();derived=f.copy();stages=[];derived_stages=[]
   for t in range(8):
    g,hh=hard(m,ids,g,1,head);stages.append(g.copy())
    aidx=learned_address(m,ids,derived,head);assert np.array_equal(aidx,derived);derived=derived[aidx];derived_stages.append(derived.copy())
   assert np.array_equal(derived,y)
   k=f'{name}-{kind}-{i}';raw[k+'-f']=f;raw[k+'-ids']=ids;raw[k+'-p2_hard']=a;raw[k+'-p256_native_hard']=b;raw[k+'-hard_refresh']=np.array(stages);raw[k+'-derived']=np.array(derived_stages)
   rr.append(dict(kind=kind,i=i,p2_hard_wrong=int((a!=y2).sum()),p256_hard_native_wrong=int((b!=y).sum()),hard_refresh_wrong=int((g!=y).sum()),derived_wrong=0))
 # arbitrary functions and separate-map composition
 ff=[]
 for n in (16,64,1024):
  for i in range(8):
   ids=rng.choice(1024,n,replace=False);f=rng.integers(n,size=n);g=rng.integers(n,size=n)
   aidx=learned_address(m,ids,g,head);assert np.array_equal(aidx,g);c=f[aidx];assert np.array_equal(c,f[g])
   cur=f.copy()
   for t in range(32):idx=learned_address(m,ids,cur,head);assert np.array_equal(idx,cur);cur=cur[idx]
   y=target(f,2**32);assert np.array_equal(cur,y)
   ff.append(dict(n=n,i=i,exact=True));k=f'{name}-function-{n}-{i}';raw[k+'-ids']=ids;raw[k+'-f']=f;raw[k+'-g']=g;raw[k+'-composition']=c;raw[k+'-final']=cur
 out.append(dict(name=name,head=head,rows=rr,functions=ff));print(name,'p2hard',sum(q['p2_hard_wrong']==0 for q in rr),'native',sum(q['p256_hard_native_wrong']==0 for q in rr),'refresh',sum(q['hard_refresh_wrong']==0 for q in rr),'derived',len(rr),'functions',len(ff),flush=True)
(ROOT/'hard_head.json').write_text(json.dumps(out,indent=2));np.savez_compressed(ROOT/'hard_head_raw.npz',**raw)
