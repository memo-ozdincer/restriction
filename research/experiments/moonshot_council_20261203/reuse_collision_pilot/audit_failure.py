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

r=json.load(open(ROOT/'scale.json'));z=np.load(ROOT/'scale_raw.npz');out=[];mods={}
for row in r['rows']:
 if not row['model'].startswith('static'):continue
 name=row['model']
 if name not in mods:
  m=orig.Model(name.rsplit('-',1)[0]);m.load_state_dict(torch.load(L/name/'final.pt',weights_only=True)['model']);m.eval();mods[name]=m
 for q in row['records']:
  if q['whole'][-1]:continue
  t=next(j for j,v in enumerate(q['whole']) if not v);key=f"{name}-{row['kind']}-{row['bank']}-{q['i']}"
  id=z[key+'-ids'];f=z[key+'-f'];truth=z[key+'-truth'];pred=z[key+'-pred'];a=f if t==0 else pred[t-1]
  assert t==0 or np.array_equal(a,truth[t-1]);sc=logits(mods[name],id,a,int(t>0));y=truth[t]
  zz={mode:decode(sc,mode) for mode in ('native','residual','margin','global')};assert np.array_equal(zz['margin'][0],pred[t])
  bad=np.flatnonzero(pred[t]!=y);native=zz['native'][0];cnt=np.bincount(native,minlength=len(y))
  out.append(dict(model=name,kind=row['kind'],bank=row['bank'],i=q['i'],t=t,power=2**t,wrong_rows=[dict(row=int(j),truth=int(y[j]),native=int(native[j]),margin=int(pred[t,j]),residual=int(zz['residual'][0][j]),global_choice=int(zz['global'][0][j]),frozen=bool(cnt[native[j]]==1),truth_rank=int((sc[j]>sc[j,y[j]]).sum()+1),native_score=float(sc[j,native[j]]),truth_score=float(sc[j,y[j]]),margin_score=float(sc[j,pred[t,j]])) for j in bad],wrong_counts={k:int((v[0]!=y).sum()) for k,v in zz.items()},residual_size=zz['margin'][1]['size']))
(ROOT/'failure.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
p.stdin.write(struct.pack('<I',0));p.stdin.flush();p.wait()
