import argparse,hashlib,json,math,time
from pathlib import Path
import numpy as np
class C:
 def __init__(self,n):
  self.n=n;self.ch=[(-1,-1)]*(n+1);self.dep=[0]*(n+1);self.zero=n
 def nd(self,a,b):
  i=len(self.ch);self.ch.append((a,b));self.dep.append(max(self.dep[a],self.dep[b])+1);return i
 def neg(self,a):return self.nd(a,a)
 def and_(self,a,b):return self.neg(self.nd(a,b))
 def or_(self,a,b):return self.nd(self.neg(a),self.neg(b))
 def xor(self,a,b):
  q=self.nd(a,b);return self.nd(self.nd(a,q),self.nd(b,q))
 def mux(self,s,a,b):return self.nd(self.nd(self.neg(s),a),self.nd(s,b))
 def fa(self,a,b,c):
  q=self.xor(a,b);return self.xor(q,c),self.or_(self.and_(a,b),self.and_(q,c))
 def add(self,A,B,style='prefix'):
  assert len(A)==len(B);n=len(A)
  if style=='ripple':
   carry=self.zero;O=[]
   for a,b in zip(A,B):
    z,carry=self.fa(a,b,carry);O.append(z)
   return O+[carry]
  P=[self.xor(a,b) for a,b in zip(A,B)];G=[self.and_(a,b) for a,b in zip(A,B)];p=P[:];g=G[:]
  # Parallel doubling prefix. Carry into bit i is group generate up to i-1.
  s=1
  while s<n:
   g2=g[:];p2=p[:]
   for i in range(s,n):
    g2[i]=self.or_(g[i],self.and_(p[i],g[i-s]));p2[i]=self.and_(p[i],p[i-s])
   g,p=g2,p2;s*=2
  return [self.xor(p,c) for p,c in zip(P,[self.zero]+g[:-1])]+[g[-1]]
 def multiply(self,A,B,style):
  n=len(A);cols=[[] for _ in range(2*n+1)]
  for i,a in enumerate(A):
   for j,b in enumerate(B):cols[i+j].append(self.and_(a,b))
  if style=='school':
   O=[self.zero]*(2*n)
   for j,b in enumerate(B):O=self.add(O,[self.zero]*j+[self.and_(a,b) for a in A]+[self.zero]*(n-j),'ripple')[:2*n]
   return O
  while max(map(len,cols))>2:
   nxt=[[] for _ in cols]
   for i,col in enumerate(cols):
    for j in range(0,len(col)-2,3):
     z,c=self.fa(*col[j:j+3]);nxt[i].append(z)
     if i+1<len(cols):nxt[i+1].append(c)
    nxt[i].extend(col[len(col)//3*3:])
   cols=nxt
  A=[col[0] if col else self.zero for col in cols];B=[col[1] if len(col)>1 else self.zero for col in cols];return self.add(A,B)[:2*n]
 def cmp(self,A,B):
  less=self.zero
  for a,b in zip(A,B):less=self.or_(self.and_(self.neg(a),b),self.and_(self.neg(self.xor(a,b)),less))
  return less
 def sort(self,A):
  def sw(i,j,up):
   s=self.cmp(A[i],A[j]);a,b=A[i],A[j]
   lo=[self.mux(s,y,x) for x,y in zip(a,b)];hi=[self.mux(s,x,y) for x,y in zip(a,b)]
   A[i],A[j]=(lo,hi) if up else (hi,lo)
  k=2
  while k<=len(A):
   j=k//2
   while j:
    for i in range(len(A)):
     q=i^j
     if q>i:sw(i,q,(i&k)==0)
    j//=2
   k*=2
  return sum(A,[])
def bits(v,w):return [(v>>i)&1 for i in range(w)]
def intbits(v):return sum(int(b)<<i for i,b in enumerate(v))
def spec(kind,n,style,rng):
 if kind in ('add','mul','mod'):
  c=C(2*n);A=list(range(n));B=list(range(n,2*n))
  if kind=='add':O=c.add(A,B,style)
  elif kind=='mul':O=c.multiply(A,B,style)
  else:
   z=c.add(A,B);out=c.add(z[:-1],[z[-1]]+[c.zero]*(n-1))[:-1]
   allones=out[0]
   for a in out[1:]:allones=c.and_(allones,a)
   O=[c.and_(a,c.neg(allones)) for a in out]
  def data():
   a=intbits(rng.integers(2,size=n));b=intbits(rng.integers(2,size=n))
   if kind=='mod':a%=2**n-1;b%=2**n-1
   v=a+b if kind=='add' else a*b if kind=='mul' else (a+b)%(2**n-1)
   return bits(a,n)+bits(b,n),bits(v,len(O))
 elif kind=='pop':
  c=C(n);L=[[i] for i in range(n)]
  while len(L)>1:
   Q=[]
   for j in range(0,len(L),2):
    if j+1==len(L):Q.append(L[j]);continue
    a,b=L[j:j+2];k=max(len(a),len(b));Q.append(c.add(a+[c.zero]*(k-len(a)),b+[c.zero]*(k-len(b))))
   L=Q
  O=L[0]
  def data():
   a=rng.integers(2,size=n).tolist();return a,bits(sum(a),len(O))
 elif kind=='sort':
  c=C(4*n);O=c.sort([list(range(4*i,4*i+4)) for i in range(n)])
  def data():
   a=rng.integers(16,size=n).tolist();return sum((bits(x,4) for x in a),[]),sum((bits(x,4) for x in sorted(a)),[])
 elif kind=='select':
  depth=int(math.log2(n));c=C(8*n+depth);L=[list(range(8*i,8*i+8)) for i in range(n)]
  for j in range(depth):
   L=[[c.mux(8*n+j,a,b) for a,b in zip(L[i],L[i+1])] for i in range(0,len(L),2)]
  O=L[0]
  def data():
   a=rng.integers(256,size=n).tolist();s=int(rng.integers(n));return sum((bits(x,8) for x in a),[])+bits(s,depth),bits(a[s],8)
 elif kind=='dag':
  # n = number of gates; style = depth, outputs, hot-parent flag.
  D,Q,hot=map(int,style.split('-'));c=C(64);prev=list(range(64));allnodes=[]
  for l in range(D):
   width=n//D+(l<n%D);new=[]
   for i in range(width):
    pool=prev[:max(2,len(prev)//8)] if hot else prev
    a,b=rng.choice(pool,2,replace=True);new.append(c.nd(int(a),int(b)))
   prev=new;allnodes+=new
  O=prev[:min(Q,len(prev))]
  def data():
   a=rng.integers(2,size=c.n).tolist();v=a+[0]
   for x,y in c.ch[c.n+1:]:v.append(1-v[x]*v[y])
   return a,[v[i] for i in O]
 else:raise ValueError(kind)
 return c,O,data
def bank(kind,n,style,transform,N,seed):
 rng=np.random.default_rng(seed);c,O,data=spec(kind,n,style,rng)
 # Generate data before transforms, so equivalence controls share examples.
 rows=[data() for _ in range(N)];y=np.array([r[1] for r in rows]);X=np.array([r[0] for r in rows]);original=len(c.ch)
 if transform=='double':
  # Equivalent output rewrites (including reconvergent double negations).
  O=[c.neg(c.neg(o)) for o in O]
 elif transform=='junk':
  for i in range(original):c.nd(int(rng.integers(c.n+1)),int(rng.integers(c.n+1)))
 v=np.zeros((N,len(c.ch)),int);v[:,:c.n]=X
 for i,(a,b) in enumerate(c.ch):
  if a>=0:v[:,i]=1-v[:,a]*v[:,b]
 assert np.array_equal(v[:,O],y),(kind,n,style,transform)
 perm=rng.permutation(len(c.ch)) if transform=='permute' else np.arange(len(c.ch));mp=np.empty(len(perm),int);mp[perm]=np.arange(len(perm));ch=np.array(c.ch)[perm];ch=np.where(ch>=0,mp[ch.clip(0)],-1);outs=mp[O];lf=ch[:,0]<0;x=np.zeros((N,len(ch),3),'f');x[:,lf,0]=1-v[:,perm[lf]];x[:,lf,1]=v[:,perm[lf]];x[:,~lf,2]=1
 fan=np.bincount(ch[ch>=0],minlength=len(ch));reach=set(O);stack=list(O)
 while stack:
  i=stack.pop()
  for j in c.ch[i]:
   if j>=0 and j not in reach:reach.add(j);stack.append(j)
 D=max(c.dep[o] for o in O);meta=dict(nodes=len(ch),gates=len(ch)-c.n-1,depth=D,outputs=len(O),max_fanout=int(fan.max()),reused=int((fan>1).sum()),irrelevant=len(ch)-len(reach),bank_sha256=hashlib.sha256(ch.tobytes()+x.tobytes()+outs.tobytes()+y.tobytes()).hexdigest(),input_output_sha256=hashlib.sha256(X.tobytes()+y.tobytes()).hexdigest())
 return ch,outs,x,y,D,meta
def execute(w,ch,outs,x,T):
 B,N,_=x.shape;H=len(w['out']);h=np.zeros((B,N,H),'f');bx=x@w['obs']+w['bias'];ix=np.flatnonzero(ch[:,0]>=0);a,b=ch[ix].T
 for _ in range(T):
  near=np.zeros_like(h);near[:,ix]=h[:,a]+h[:,b];h=np.tanh(h@w['self']+near@w['near']+bx)
 z=h[:,outs]@w['out']+w['ob'][0];return np.exp(-np.logaddexp(0.,-z))
SPECS=[]
def add(kind,ns,style,N,transform='none'):
 for n in ns:SPECS.append((kind,n,style,transform,N))
add('add',(64,256,1024),'prefix',8);add('add',(64,256),'ripple',4)
add('mul',(16,32,64),'carrysave',8);add('mul',(16,),'school',4)
add('pop',(128,512,2048),'prefix',8);add('sort',(16,32,64),'bitonic',8)
add('mod',(16,64,256),'prefix',8);add('select',(16,64,256),'mux',16)
for n,D,Q,hot in [(100,10,4,0),(1000,10,16,0),(10000,10,16,0),(100000,10,16,0),(10000,50,16,0),(10000,100,16,0),(100000,10,256,0),(10000,10,16,1)]:add('dag',(n,),f'{D}-{Q}-{hot}',4 if n>=100000 else 8)
for t in ('permute','double','junk'):add('add',(64,),'prefix',8,t)
def main(a):
 kind,n,style,transform,N=SPECS[a.spec];start=time.time();ch,o,x,y,D,meta=bank(kind,n,style,transform,N,66100+n)
 r=json.loads(Path(a.policy).read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};T=2*(D+1);p=np.concatenate([execute(w,ch,o,x[i:i+2],T) for i in range(0,len(x),2)]);q=np.where(y,p,1-p);greedy=(p>.5)==y
 R=dict(spec=a.spec,kind=kind,width=n,style=style,transform=transform,seed=r['seed'],mode=r['mode'],n=N,meta=meta,ticks=T,node_ticks=N*len(ch)*T,greedy_word=int(greedy.all(1).sum()),greedy_bit=float(greedy.mean()),expected_word=float(q.astype('d').prod(1).mean()),mean_log_p_correct_word=float(np.log(q.astype('d').clip(1e-300)).sum(1).mean()),seconds=time.time()-start,policy_sha256=hashlib.sha256(Path(a.policy).read_bytes()).hexdigest())
 Path(a.out).write_text(json.dumps(R)+'\n');print(a.spec,r['seed'],r['mode'],R['greedy_word'],N,round(R['seconds'],2),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--spec',type=int,required=True);p.add_argument('--policy',required=True);p.add_argument('--out',required=True);main(p.parse_args())
