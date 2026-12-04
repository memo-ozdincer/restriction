from trace import *
from fractions import Fraction as Q
J=24;PH=24;NSTEP=400
patterns=[((0,1),(1,0)),((0,0),(1,1)),((0,0),(1,0),(1,1),(0,1))]
def arithmetic(pattern,c,end):
 rows=[None]
 for i in range(1,end+1):
  a,b=pattern[(i-1)%len(pattern)];v=a+b+c;rows.append((v%2,v//2));c=v//2
 return rows
def build(s,pattern,c):
 p,w=load(s);F0=setup(w);L=len(pattern);M=J+L-1;END=M+PH+1;tags=[(*a,0,0) for a in pattern];source=(0,0,1,c);row=arithmetic(pattern,c,M+L)
 def F(x,y,r):return F0(x,y,tags[r])
 def residual(i):return (i-1)%L
 def widen(x,y):return hull(x,y)
 def pad(x):return np.clip(x+np.array([[-1e-6],[1e-6]]),-R,R)
 def closure(z,step):
  for n in range(NSTEP):
   a=step(z)
   if contains(z,a):return z,n
   z=widen(z,a)
  return None,NSTEP
 # Warmup before source reaches, periodic residue only, simultaneous.
 z=np.zeros((L,2,H))
 for t in range(J):z=np.array([F(z[r],z[(r-1)%L],r) for r in range(L)])
 W,n=closure(np.stack([pad(x) for x in z]),lambda z:np.array([F(z[r],z[(r-1)%L],r) for r in range(L)]))
 if W is None:return dict(stage='warmup')
 # Explicit boundary prefix incl every residue, time T=M+PH+1.
 z=np.zeros((M+1,2,H));base=[z.copy()]
 def step(z):return np.array([F0(z[0],None,source)]+[F(z[i],z[i-1],residual(i)) for i in range(1,M+1)])
 for t in range(END):z=step(z);base.append(z.copy())
 Tail,n=closure(np.stack([pad(x) for x in z]),step)
 if Tail is None:return dict(stage='boundary')
 def read(z,out):
  return min(float(z[0]@np.maximum(w[k]*(1 if v else -1),0)+z[1]@np.minimum(w[k]*(1 if v else -1),0)+w[k+'_b'][0]*(1 if v else -1)) for k,v in zip(('sum','carry'),out))
 m=min(read(Tail[i],row[i]) for i in range(1,M+1))
 if m<=0:return dict(stage='boundary_readout',margin=m)
 B=[];prev=W
 for phase in range(PH+1):
  q=np.empty_like(W)
  for i in range(J,M+1):
   r=residual(i);q[r]=pad(base[i+phase][i])
   if phase==PH:
    q[r]=hull(q[r],Tail[i])
    for t in range(i+PH,END+1):q[r]=hull(q[r],base[t][i])
  def stepB(q):
   v=np.array([F(prev[r],q[(r-1)%L],r) for r in range(L)])
   if phase==PH:
    u=np.array([F(q[r],q[(r-1)%L],r) for r in range(L)])
    v=hull(v,u)
   return v
  q,n=closure(q,stepB)
  if q is None:return dict(stage='phase',phase=phase)
  B.append(q);prev=q
 m2=min(read(B[-1][residual(i)],row[i]) for i in range(M+1,M+L+1))
 if m2<=0:return dict(stage='phase_readout',margin=m2)
 return dict(stage='candidate',W=W.tolist(),Tail=Tail.tolist(),B=[x.tolist() for x in B],margin=min(m,m2))
def verify(s,pattern,c,r):
 p,w0=load(s);w={k:b.dyadic(v) for k,v in w0.items()};L=len(pattern);M=J+L-1;END=M+PH+1;eps=Q('1e-5');zero=((Q(0),)*H,)*2;full=((-Q('1.00002'),)*H,(Q('1.00002'),)*H)
 def cv(z):return tuple(tuple(Q(str(x)) for x in v) for v in z)
 W=list(map(cv,r['W']));Tail=list(map(cv,r['Tail']));B=[list(map(cv,z)) for z in r['B']]
 assert len(W)==L and len(Tail)==M+1 and len(B)==PH+1 and all(len(z)==L for z in B)
 allboxes=[*W,*Tail,*[v for z in B for v in z]]
 if not all(b.contain(z,full) and all(a<=v for a,v in zip(*z)) for z in allboxes):return dict(proved=False,failed='box')
 def off(tag):return tuple(sum(Q(v)*w['obs'][i][j] for i,v in enumerate(tag))+w['bias'][j] for j in range(H))
 obs=[off((*a,0,0)) for a in pattern];source=off((0,0,1,c))
 def F0(x,y,o):
  u=b.mul(x,w['self'])
  if y is not None:u=b.add(u,b.mul(y,w['near']))
  return tuple(tuple(b.tanh_bound(v,bool(i))+(-eps if i==0 else eps) for v in row) for i,row in enumerate(b.shift(u,o)))
 def F(x,y,r):return F0(x,y,obs[r])
 def idx(i):return (i-1)%L
 def step(z):return [F0(z[0],None,source)]+[F(z[i],z[i-1],idx(i)) for i in range(1,M+1)]
 def check(x,z,tag):
  if not b.contain(x,z):raise RuntimeError(tag)
 def read(z,out):return min((lambda q,v:q[0][0] if v else -q[1][0])(b.shift(b.mul(z,tuple((v,) for v in w[k])),(w[k+'_b'][0],)),v) for k,v in zip(('sum','carry'),out))
 try:
  z=[zero]*L
  for t in range(J):z=[F(z[i],z[(i-1)%L],i) for i in range(L)]
  for i in range(L):check(z[i],W[i],('warmup_entry',i));check(F(W[i],W[(i-1)%L],i),W[i],('warmup_inv',i))
  z=[zero]*(M+1)
  for t in range(1,END+1):
   z=step(z)
   for i in range(J,M+1):
    if t>=i:check(z[i],B[min(t-i,PH)][idx(i)],('boundary_phase',i,t))
  for i in range(M+1):check(z[i],Tail[i],('boundary_tail_entry',i))
  a=step(Tail)
  for i in range(M+1):check(a[i],Tail[i],('boundary_tail',i))
  for i in range(J,M+1):check(Tail[i],B[-1][idx(i)],('boundary_tail_inclusion',i))
  prev=W
  for phase,q in enumerate(B):
   for i in range(L):check(F(prev[i],q[(i-1)%L],i),q[i],('phase',phase,i))
   prev=q
  for i in range(L):check(F(B[-1][i],B[-1][(i-1)%L],i),B[-1][i],('terminal',i))
  gold=arithmetic(pattern,c,M+2*L)
  # Explicit all future tags: carry periodic eventually, deterministic transducer.
  assert gold[M+1:M+L+1]==gold[M+L+1:M+2*L+1]
  m=min([read(Tail[i],gold[i]) for i in range(1,M+1)]+[read(B[-1][idx(i)],gold[i]) for i in range(M+1,M+L+1)])
  if m<=0:raise RuntimeError('readout')
  return dict(proved=True,entry=f'max({END},W+{PH})',margin=str(m),epsilon='1e-5',pattern=pattern,carry=c,stream=s)
 except RuntimeError as e:return dict(proved=False,failed=str(e))
if __name__=='__main__':
 for s,pat,c in product((1,2),patterns,(0,1)):
  t=time.monotonic();r=build(s,pat,c);r.update(stream=s,pattern=pat,carry=c,source_sha=b.hashfile(load(s)[0]));print(s,pat,c,r['stage'],r.get('phase'),r.get('margin'),flush=True)
  if r['stage']=='candidate':r['proof']=verify(s,pat,c,r);print(r['proof'],flush=True)
  r['seconds']=time.monotonic()-t;(P/f'periodic-{s}-{"".join(str(z) for a in pat for z in a)}-{c}.json').write_text(json.dumps(r,indent=2)+'\n')
