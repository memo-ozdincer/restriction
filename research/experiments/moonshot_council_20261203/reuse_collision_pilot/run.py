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
names=['static-key-42','static-key-43','dynamic-key-42'];kinds=['cycle','rewired','random'];modes=['native','residual','margin','global']
rec=[];raw={};models={}
for name in names:
 m=orig.Model(name.rsplit('-',1)[0]);m.load_state_dict(torch.load(L/name/'final.pt',weights_only=True)['model']);m.eval();models[name]=m
 z=np.load(L/name/'refresh_scale.npz')
 for kind in kinds:
  prefix='1024-256-'+kind+'_';ids=z[prefix+'ids'][:16];fs=z[prefix+'f'][:16]
  for i,(id,f) in enumerate(zip(ids,fs)):
   y=target(f,2);check(y,f,2);sc=logits(m,id,f,1);a=sc.argmax(-1);r=dict(model=name,kind=kind,i=i,wrong_greedy=int((a!=y).sum()),modes={})
   assert np.array_equal(a,z[prefix+'native_trace'][i,1]) if i<8 else True
   for mode in modes:
    b,c=decode(sc,mode);r['modes'][mode]=dict(whole=bool(np.array_equal(b,y)),wrong=int((b!=y).sum()),**c)
    if 'rows'in c:
     mask=np.ones(len(y),bool);mask[c['rows']]=False;r['modes'][mode]['frozen_wrong']=int((a[mask]!=y[mask]).sum())
    raw[f'{name}-{kind}-{i}-{mode}']=b
   raw[f'{name}-{kind}-{i}-truth']=y;rec.append(r)
  print(name,kind,{mode:sum(x['modes'][mode]['whole'] for x in rec if x['model']==name and x['kind']==kind) for mode in modes},flush=True)
(ROOT/'p2.json').write_text(json.dumps(rec,indent=2));np.savez_compressed(ROOT/'p2_raw.npz',**raw)
static=[x for x in rec if x['model'].startswith('static')]
q={mode:sum(x['modes'][mode]['whole'] for x in static)/len(static) for mode in modes};choice='margin' if q['margin']>=.9 else 'residual' if q['residual']>=.9 else None
print('gate',q,choice,flush=True)
if choice is None:
 p.stdin.write(struct.pack('<I',0));p.stdin.flush();p.wait();sys.exit(0)
# no tuning; evaluate original same panel + disjoint fresh maps per static model.
out=[];arrays={};rng=np.random.default_rng(903222)
for name in names:
 m=models[name];z=np.load(L/name/'refresh_scale.npz')
 for kind in kinds:
  prefix='1024-256-'+kind+'_';banks=[('existing',z[prefix+'ids'][:16],z[prefix+'f'][:16])]
  if name.startswith('static'):
   ids,fs,_=orig.gen(rng,16,1024,256,cycle=kind!='random')
   if kind=='rewired':
    for j in range(len(fs)):
     a,b=rng.choice(1024,2,replace=False);fs[j,[a,b]]=fs[j,[b,a]]
   banks.append(('fresh',ids,fs))
  for bank,ids,fs in banks:
   rr=[]
   for i,(id,f) in enumerate(zip(ids,fs)):
    a,c=decode(logits(m,id,f,0),choice);tr=[a.copy()];cost=[c['size']];times=[c['time']]
    for t in range(8):
     a,c=decode(logits(m,id,a,1),choice);tr.append(a.copy());cost.append(c['size']);times.append(c['time'])
    y=np.stack([target(f,2**j) for j in range(9)]);check(y[-1],f,256)
    arr=np.array(tr);rr.append(dict(i=i,whole=[bool(np.array_equal(a,b)) for a,b in zip(arr,y)],wrong=(arr!=y).sum(-1).tolist(),residual_sizes=cost,decoder_seconds=sum(times)))
    key=f'{name}-{kind}-{bank}-{i}';arrays[key+'-ids']=id;arrays[key+'-f']=f;arrays[key+'-truth']=y;arrays[key+'-pred']=arr
   row=dict(model=name,kind=kind,bank=bank,n=len(rr),complete=sum(z['whole'][-1] for z in rr),all_stages=sum(all(z['whole']) for z in rr),records=rr);out.append(row);print('scale',name,kind,bank,row['complete'],row['all_stages'],flush=True)
   (ROOT/'scale.json').write_text(json.dumps(dict(choice=choice,rows=out),indent=2));np.savez_compressed(ROOT/'scale_raw.npz',**arrays)
p.stdin.write(struct.pack('<I',0));p.stdin.flush();p.wait()
