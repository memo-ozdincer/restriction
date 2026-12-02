import sys,json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(ROOT));import audit as p
A=p.a;C=16;N=512;T=31

def make(kind,seed):
 rng=np.random.default_rng(seed);x=np.zeros((N,C+1,33),'f');lens=[]
 for i in range(N):
  f=rng.integers(C,size=C);start=int(rng.integers(C))
  if kind=='tail':
   order=rng.permutation(C);length=int(rng.integers(10,16));f[order[:length]]=order[1:length+1];f[order[length]]=order[length];start=int(order[0]);lens.append(length)
  else:lens.append(0)
  # Require nonbijective by construction; random collision overwhelmingly likely.
  assert len(np.unique(f))<C
  order=rng.permutation(C);x[i,np.arange(C)+1,order]=1;x[i,np.arange(C)+1,C+f[order]]=1;x[i,0,start]=1;x[i,0,-1]=1
 y=A.oracle(x,T);lens=np.array(lens)
 if kind=='tail':assert all(len(set(row[:l]))==l and np.all(row[l-1:]==row[l-1]) for row,l in zip(y,lens))
 return x,y,lens

def cf():
 rng=np.random.default_rng(202612027);x,y,_=make('tail',202612026);z=x.copy()
 for i,row in enumerate(x):
  key=int(row[0,:C].argmax());j=int(np.flatnonzero(row[1:,:C].argmax(1)==key)[0])+1
  old=int(row[j,C:2*C].argmax());new=int(rng.choice(np.delete(np.arange(C),old)));z[i,j,C:2*C]=0;z[i,j,C+new]=1
 yy=A.oracle(z,T);mask=y[:,10]!=yy[:,10];return x[mask],y[mask],z[mask],yy[mask]
def pred(w,x,h):return np.concatenate([p.forward(w,z,h,'rotate0') for z in np.array_split(x,8)]).argmax(-1)
B={k:make(k,202612024+i) for i,k in enumerate(('random','tail'))};X,Y,Z,YY=cf();out=[]
for path in sorted((ROOT/'trajectory/results/pointer').glob('*.json')):
 d=json.loads(path.read_text());ws=A.load_pt(path.with_suffix('.pt'));e={}
 for name in ('t0','t600','mean4','mean12','trailing'):
  w=ws[name];e[name]={}
  for kind,(x,y,lens) in B.items():
   ok=pred(w,x,T)==y;rec=dict(n=N,horizons={str(h):dict(correct=int(ok[:,h-1].sum()),all_steps=int(ok[:,:h].all(1).sum())) for h in (1,4,7,11,15,31)},bank_sha256=hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest())
   if kind=='tail':rec['until_first_fixed_point']=sum(bool(row[:l].all()) for row,l in zip(ok,lens))
   e[name][kind]=rec
  z=pred(w,X,11);zz=pred(w,Z,11);e[name]['cf']=dict(n=len(Y),both=int(((z[:,-1]==Y[:,10])&(zz[:,-1]==YY[:,10])).sum()),bank_sha256=hashlib.sha256(X.tobytes()+Y.tobytes()+Z.tobytes()+YY.tobytes()).hexdigest())
 out.append(dict(file=path.name,seed=d['seed'],objective=d['objective'],eval=e))
print(json.dumps(out,indent=2))
