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
names=['static-key-42','static-key-43','dynamic-key-42'];kinds=['cycle','rewired','random'];models={};rows=[]
for name in names:
 m=orig.Model(name.rsplit('-',1)[0]);m.load_state_dict(torch.load(L/name/'final.pt',weights_only=True)['model']);m.eval();models[name]=m
 zz=np.load(L/name/'refresh_scale.npz')
 for kind in kinds:
  pref='1024-256-'+kind+'_'
  for i,(id,f) in enumerate(zip(zz[pref+'ids'][:16],zz[pref+'f'][:16])):
   z=logits(m,id,f,1);y=target(f,2);rec=dict(model=name,kind=kind,i=i,methods={})
   for mode in ('margin','residual'):
    a,c=decode(z,mode);b,e,w=swap(z,a);rec['methods'][mode]=dict(wrong_before=int((a!=y).sum()),wrong_after=int((b!=y).sum()),swaps=e,work=w)
   rows.append(rec)
  print(name,kind,[sum(x['methods'][k]['wrong_after']==0 for x in rows if x['model']==name and x['kind']==kind) for k in ('margin','residual')],flush=True)
a=np.load(ROOT/'scale_raw.npz');fail=json.load(open(ROOT/'failure.json'));fr=[]
for x in fail:
 name=x['model'];key=f"{name}-{x['kind']}-{x['bank']}-{x['i']}";t=x['t'];id=a[key+'-ids'];f=a[key+'-f'];p0=a[key+'-pred'];y=a[key+'-truth'][t]
 z=logits(models[name],id,f if t==0 else p0[t-1],int(t>0));row=dict(key=key,t=t,methods={})
 for mode in ('margin','residual'):
  v,c=decode(z,mode);b,e,w=swap(z,v);row['methods'][mode]=dict(wrong_before=int((v!=y).sum()),wrong_after=int((b!=y).sum()),swaps=e,work=w)
 fr.append(row)
(ROOT/'swap_p2.json').write_text(json.dumps(dict(rows=rows,first_fail=fr),indent=2))
good=sum(x['methods']['margin']['wrong_after']==0 for x in rows if x['model'].startswith('static'));fg=sum(x['methods']['margin']['wrong_after']==0 for x in fr);print('gate',good,fg,flush=True)
if good>=95 and fg>=8:
 out=[];raw={};sr=json.load(open(ROOT/'scale.json'))['rows']
 for row in sr:
  name=row['model']
  if not name.startswith('static'):continue
  m=models[name];part=[]
  for q in row['records']:
   key=f"{name}-{row['kind']}-{row['bank']}-{q['i']}";id=a[key+'-ids'];f=a[key+'-f'];y=a[key+'-truth']
   v=f;pred=[];mm=[];sizes=[];ww=0;ts=time.perf_counter()
   for t in range(9):
    z=logits(m,id,v,int(t>0));v,c=decode(z,'margin');v,e,w=swap(z,v);pred.append(v.copy());mm.append(e);sizes.append(c['size']);ww+=w
   pred=np.array(pred);assert np.array_equal(y[-1],target(f,256));part.append(dict(i=q['i'],wrong=(pred!=y).sum(-1).tolist(),swaps=mm,sizes=sizes,work=ww,seconds=time.perf_counter()-ts));raw[key]=pred
  out.append(dict(model=name,kind=row['kind'],bank=row['bank'],complete=sum(v['wrong'][-1]==0 for v in part),all_stages=sum(not any(v['wrong']) for v in part),records=part));print('scale',name,row['kind'],row['bank'],out[-1]['complete'],flush=True)
 (ROOT/'swap_scale.json').write_text(json.dumps(out,indent=2));np.savez_compressed(ROOT/'swap_scale_raw.npz',**raw)
p.stdin.write(struct.pack('<I',0));p.stdin.flush();p.wait()
