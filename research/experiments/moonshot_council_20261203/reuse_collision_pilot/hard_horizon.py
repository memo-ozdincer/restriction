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

def soft(m,ids,f,T):return logits(m,ids,f,T).argmax(-1)
rng=np.random.default_rng(98322);old=np.load(ROOT/'horizon_raw.npz');out=[];raw={}
for name,head in [('static-key-42',1),('static-key-43',3)]:
 m=orig.Model('static-key');m.load_state_dict(torch.load(L/name/'final.pt',weights_only=True)['model']);m.eval();banks=[]
 banks.append(('perm1024',[ (old[f'{name}-{i}-ids'],old[f'{name}-{i}-f']) for i in range(16)]))
 for n in (16,64,1024):banks.append((f'func{n}',[(rng.choice(1024,n,replace=False),rng.integers(n,size=n)) for i in range(8)]))
 for kind,bank in banks:
  rr=[]
  for i,(ids,f) in enumerate(bank):
   g=f.copy();s=f.copy();truth=[f.copy()];ph=[g.copy()];ps=[s.copy()]
   for t in range(32):
    g,_=hard(m,ids,g,1,head);s=soft(m,ids,s,1);truth.append(target(f,2**(t+1)));ph.append(g.copy());ps.append(s.copy())
   y=np.array(truth);ph=np.array(ph);ps=np.array(ps);r=dict(i=i,hard_wrong=(ph!=y).sum(-1).tolist(),soft_wrong=(ps!=y).sum(-1).tolist(),image=[len(set(t)) for t in y],changed=[int((t!=np.arange(len(f))).sum()) for t in y])
   rr.append(r);key=f'{name}-{kind}-{i}';raw[key+'-ids']=ids;raw[key+'-f']=f;raw[key+'-truth']=y;raw[key+'-hard']=ph;raw[key+'-soft']=ps
  row=dict(name=name,kind=kind,n=len(rr),hard_p256=sum(r['hard_wrong'][8]==0 for r in rr),hard_p32=sum(r['hard_wrong'][32]==0 for r in rr),hard_all=sum(not any(r['hard_wrong']) for r in rr),soft_p256=sum(r['soft_wrong'][8]==0 for r in rr),soft_p32=sum(r['soft_wrong'][32]==0 for r in rr),soft_all=sum(not any(r['soft_wrong']) for r in rr),rows=rr);out.append(row);print(name,kind,{k:v for k,v in row.items() if k!='rows'},flush=True)
(ROOT/'hard_horizon.json').write_text(json.dumps(out,indent=2));np.savez_compressed(ROOT/'hard_horizon_raw.npz',**raw)
