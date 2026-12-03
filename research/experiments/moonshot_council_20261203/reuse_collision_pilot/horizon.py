import sys,json,subprocess,struct,time,hashlib
from pathlib import Path
import numpy as np,torch
ROOT=Path(__file__).parent;L=ROOT.parent/'latent_pilot'
sys.path.insert(0,str(L));import run as orig
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
p=subprocess.Popen(['/opt/homebrew/bin/python3',str(ROOT/'worker.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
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

def swap(z,a,maxswap=8):
 a=a.copy();n=len(a);r=np.arange(n);moves=[];work=0
 for _ in range(maxswap):
  q=z[:,a].astype(np.float64);dia=q[r,r];gain=q+q.T-dia[:,None]-dia[None,:];np.fill_diagonal(gain,-np.inf);work+=n*n
  i,j=np.unravel_index(gain.argmax(),gain.shape);v=float(gain[i,j])
  if v<=1e-8:break
  old=float(z[r,a].astype(np.float64).sum());a[i],a[j]=a[j],a[i];new=float(z[r,a].astype(np.float64).sum());assert abs(new-old-v)<1e-6
  moves.append([int(i),int(j),v])
 return a,moves,work

def cycle_power(f,p):
 y=np.empty_like(f);seen=np.zeros(len(f),bool)
 for i in range(len(f)):
  if seen[i]:continue
  c=[];j=i
  while not seen[j]:
   seen[j]=True;c.append(j);j=int(f[j])
  assert j==i
  for t,j in enumerate(c):y[j]=c[(t+p)%len(c)]
 return y
rng=np.random.default_rng(992341);r=[];raw={}
for name in ('static-key-42','static-key-43'):
 m=orig.Model('static-key');m.load_state_dict(torch.load(L/name/'final.pt',weights_only=True)['model']);m.eval();rows=[]
 for i in range(16):
  while True:
   ids=rng.permutation(1024);f=rng.permutation(1024)
   if all((cycle_power(f,2**n)!=np.arange(1024)).sum()>=512 for n in (20,32)):break
  truth=np.stack([cycle_power(f,2**t) for t in range(33)]);assert all(np.array_equal(y,target(f,2**t)) for t,y in enumerate(truth))
  a=f.copy();pp=[];cost=[];moves=[];work=0;tt=time.perf_counter()
  for t in range(33):
   z=logits(m,ids,a,int(t>0));a,c=decode(z,'margin');a,e,w=swap(z,a);pp.append(a.copy());cost.append(c['size']);moves.append(e);work+=w
  pp=np.array(pp);row=dict(i=i,wrong=(pp!=truth).sum(-1).tolist(),swaps=moves,collision_sizes=cost,swap_score_entries=work,seconds=time.perf_counter()-tt);rows.append(row)
  key=f'{name}-{i}';raw[key+'-ids']=ids;raw[key+'-f']=f;raw[key+'-truth']=truth;raw[key+'-pred']=pp;print(name,i,'p20/32 wrong',row['wrong'][20],row['wrong'][32],'all',not any(row['wrong']),flush=True)
 r.append(dict(model=name,p20=sum(q['wrong'][20]==0 for q in rows),p32=sum(q['wrong'][32]==0 for q in rows),all_stages=sum(not any(q['wrong']) for q in rows),rows=rows))
 (ROOT/'horizon.json').write_text(json.dumps(r,indent=2));np.savez_compressed(ROOT/'horizon_raw.npz',**raw)
p.stdin.write(struct.pack('<I',0));p.stdin.flush();p.wait()
