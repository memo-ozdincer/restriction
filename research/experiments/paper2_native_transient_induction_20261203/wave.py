from pathlib import Path
import sys,json,time,numpy as np
from itertools import product
P=Path(__file__).resolve().parent;A=P.parent/'paper2_automated_certification_20261203';sys.path.insert(0,str(A));from synthesize import dyadic,hashfile,Q,mul,shift,add,tanh_bound,contain,lin
J=24;PHASE=24;E=1e-5;R=1.00002;PAD=1e-6

def src(s,tag,c):
 r=json.load(open(A/'adder_context'/f'K3-noise30-{s}.json'));p=P.parent/r['source'];assert hashfile(p)==r['source_sha'];w={k:np.asarray(v,dtype='d') for k,v in json.load(open(p))['weights'].items()};return p,w

def build(s,a,c):
 p,w=src(s,a,c);S,N=w['self'],w['near'];H=len(w['bias']);o=np.array([*a,0,0])@w['obs']+w['bias'];l=np.array([0,0,1,c])@w['obs']+w['bias'];zero=np.zeros((2,H));pm=np.array([[-PAD],[PAD]])
 def F(x,y=None,source=False):return np.tanh(lin(x,S)+(0 if y is None else lin(y,N))+(l if source else o))+np.array([[-E],[E]])
 def hull(x,y):return np.stack([np.minimum(x[0],y[0]),np.maximum(x[1],y[1])])
 def widen(b,z):return np.clip(hull(b,z+pm),-R,R)
 def contains(b,z):return np.all((z[0]>=b[0])&(z[1]<=b[1]))
 # Pre-wave homogeneous finite warmup.
 z=zero.copy();pre=[z]
 for t in range(J):z=F(z,z);pre.append(z)
 W=np.clip(z+pm,-R,R)
 for t in range(200):
  z=F(W,W)
  if contains(W,z):break
  W=widen(W,z)
 else:return dict(stage='prewave_closure',source_sha=hashfile(p))
 # Explicit finite boundary prefix and stationary closure.
 h=np.stack([zero.copy() for _ in range(J+1)]);base=[h.copy()]
 for t in range(J+PHASE+1):
  h=np.stack([F(h[0],source=True)]+[F(h[i],h[i-1]) for i in range(1,J+1)]);base.append(h.copy())
 T=np.clip(h+pm,-R,R)
 for t in range(200):
  z=np.stack([F(T[0],source=True)]+[F(T[i],T[i-1]) for i in range(1,J+1)])
  if all(contains(x,y) for x,y in zip(T,z)):break
  T=np.stack([widen(x,y) for x,y in zip(T,z)])
 else:return dict(stage='boundary_closure',source_sha=hashfile(p))
 def margin(b,k,y):
  z=lin(b,w[k][:,None]).ravel()+w[k+'_b'][0];return z[0] if y else -z[1]
 if min(min(margin(x,'carry',c),margin(x,'sum',1-c)) for x in T[1:])<=0:return dict(stage='boundary_readout',source_sha=hashfile(p))
 B=[];prev=W
 for k in range(PHASE+1):
  # start with finite boundary at corresponding phase; final includes full boundary invariant.
  z=base[J+k][J]
  if k==PHASE:
   z=hull(z,T[J]);z=hull(z,base[J+k+1][J])
  z=np.clip(z+pm,-R,R)
  for it in range(500):
   img=F(prev,z)
   if k==PHASE:img=hull(img,F(z,z))
   if contains(z,img):break
   z=widen(z,img)
  else:return dict(stage='wave_closure',failed_phase=k,source_sha=hashfile(p))
  B.append(z);prev=z
 minmargin=min(margin(B[-1],'carry',c),margin(B[-1],'sum',1-c))
 if minmargin<=0:return dict(stage='wave_readout',margin=float(minmargin),source_sha=hashfile(p),phase_widths=[float((z[1]-z[0]).max()) for z in B])
 return dict(stage='candidate',source_sha=hashfile(p),W=W.tolist(),T=T.tolist(),B=[x.tolist() for x in B],margin=float(minmargin))

def verify(s,a,c,candidate):
 p,raw=src(s,a,c);assert hashfile(p)==candidate['source_sha'];w={k:dyadic(v) for k,v in raw.items()};S,N=w['self'],w['near'];H=len(w['bias']);zero=((Q(0),)*H,)*2;e=Q('1e-5');r=Q('1.00002')
 cv=lambda x:tuple(tuple(Q(str(z)) for z in y) for y in x)
 W=cv(candidate['W']);T=[cv(x) for x in candidate['T']];B=[cv(x) for x in candidate['B']]
 assert len(T)==J+1 and len(B)==PHASE+1
 def off(tag):return tuple(sum(Q(v)*w['obs'][j][i] for j,v in enumerate(tag))+w['bias'][i] for i in range(H))
 o=off([*a,0,0]);l=off([0,0,1,c]);full=((-r,)*H,(r,)*H)
 def F(x,y=None,source=False):
  u=mul(x,S)
  if y is not None:u=add(u,mul(y,N))
  return tuple(tuple(tanh_bound(v,bool(i))+(-e if i==0 else e) for v in row) for i,row in enumerate(shift(u,l if source else o)))
 def margin(b,k,y):
  q=shift(mul(b,tuple((v,) for v in w[k])),(w[k+'_b'][0],));return q[0][0] if y else -q[1][0]
 def boxok(x):return all(z<=y for z,y in zip(*x)) and contain(x,full)
 if not all(boxok(x) for x in [W,*T,*B]):return dict(proved=False,failed='box')
 z=zero
 for t in range(J):z=F(z,z)
 if not contain(z,W):return dict(proved=False,failed='warmup_entry')
 if not contain(F(W,W),W):return dict(proved=False,failed='warmup_inv')
 h=[zero]*(J+1);rows=[]
 for t in range(1,J+PHASE+2):
  h=[F(h[0],source=True)]+[F(h[i],h[i-1]) for i in range(1,J+1)]
  if J<=t<=J+PHASE:
   k=t-J
   if not contain(h[J],B[k]):return dict(proved=False,failed='boundary_phase',phase=k)
  if t==J+PHASE+1:
   if not all(contain(x,y) for x,y in zip(h,T)):return dict(proved=False,failed='boundary_tail_entry')
   if not contain(T[J],B[-1]):return dict(proved=False,failed='boundary_tail_inclusion')
 for i,x in enumerate(T):
  y=F(x,source=True) if i==0 else F(x,T[i-1])
  if not contain(y,x):return dict(proved=False,failed='boundary_tail_invariance',i=i)
 margins=[]
 for i in range(1,J+1):
  q=[margin(T[i],'carry',c),margin(T[i],'sum',1-c)]
  if min(q)<=0:return dict(proved=False,failed='boundary_readout',i=i)
  margins+=q
 prev=W
 for k,x in enumerate(B):
  y=F(prev,x)
  if not contain(y,x):return dict(proved=False,failed='wave_invariance',phase=k)
  prev=x
 if not contain(F(B[-1],B[-1]),B[-1]):return dict(proved=False,failed='wave_tail')
 q=[margin(B[-1],'carry',c),margin(B[-1],'sum',1-c)];margins+=q
 if min(q)<=0:return dict(proved=False,failed='wave_readout')
 # Sufficient uniform bound max(J+PHASE+1,W+PHASE), not W+PHASE alone for short words.
 return dict(proved=True,entry='max(49, W+24)',min_margin=str(min(margins)),epsilon='1e-5',checked_boundary_nodes=J+1,checked_phases=PHASE+1)

if __name__=='__main__':
 for s,a,c in product((1,2),((1,0),(0,1)),(0,1)):
  t=time.monotonic();r=build(s,a,c);r.update(stream=s,tag=a,carry=c)
  if r['stage']=='candidate':r['proof']=verify(s,a,c,r)
  r['seconds']=time.monotonic()-t
  (P/f'wave-{s}-{a[0]}{a[1]}-{c}.json').write_text(json.dumps(r,indent=2)+'\n');print(s,a,c,r['stage'],r.get('failed_phase'),r.get('proof'),r['seconds'],flush=True)
