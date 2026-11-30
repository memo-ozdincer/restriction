import argparse,functools,hashlib,importlib.util,json,math,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
def module(name,file):
 s=importlib.util.spec_from_file_location(name,ROOT/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
# Frozen original model has "left" sum matrix, obs and categorical output.
def execute(w,children,x,outs,T):
 B,N,_=x.shape;H=len(w['bias']);h=np.zeros((B,N,H),'f');bx=x@w['obs']+w['bias'];ix=np.flatnonzero(children[:,0]>=0);ch=children[ix];mask=ch>=0;ids=ch.clip(0)
 for _ in range(T):
  near=np.zeros_like(h)
  for j in range(ch.shape[1]):near[:,ix]+=h[:,ids[:,j]]*mask[None,:,j,None]
  h=np.tanh(h@w['self']+near@w['left']+bx)
 z=h[:,outs]@w['out']+w['ob'];p=np.exp(z-z.max(-1,keepdims=True));return p/p.sum(-1,keepdims=True)
class Graph:
 def __init__(self,C):self.C=C;self.ch=[];self.obs=[];self.dep=[];self.values=[]
 def leaf(self,v):
  i=len(self.ch);self.ch.append([]);self.obs.append(v);self.dep.append(0);self.values.append(v);return i
 def gate(self,k,children,op):
  i=len(self.ch);self.ch.append(children);self.obs.append(self.C+k);self.dep.append(1+max(self.dep[j] for j in children));self.values.append(op([self.values[j] for j in children]));return i
 def arrays(self,outs):
  W=max(2,max(map(len,self.ch)));ch=np.full((len(self.ch),W),-1,int)
  for i,c in enumerate(self.ch):ch[i,:len(c)]=c
  x=np.eye(self.C+2,dtype='f')[np.array(self.obs)][None];y=np.array([self.values[o] for o in outs]);return ch,x,np.array(outs),y,max(self.dep[o] for o in outs)
def mm(g,k,children,fold=False):
 op=min if k==0 else max
 if len(children)==1:return children[0]
 if fold and len(children)>2:
  m=len(children)//2;children=[mm(g,k,children[:m],True),mm(g,k,children[m:],True)]
 return g.gate(k,children,op)
def qbf(rng,n):
 # Dense truth table from randomly selected 3-literal clauses; dual formulas
 # with negated matrix and swapped quantifiers give exactly complementary labels.
 a=(np.arange(2**n)[:,None]>>np.arange(n-1,-1,-1))&1;matrix=np.ones(len(a),bool)
 for _ in range(2*n):
  ix=rng.choice(n,3,replace=False);sign=rng.integers(2,size=3);matrix&=np.any(a[:,ix]==sign,1)
 q=rng.integers(2,size=n);r=[]
 for dual in (False,True):
  v=matrix^dual;k=q^dual;g=Graph(3);L=[g.leaf(2*int(z)) for z in v];z=v.copy()
  for op in k[::-1]:
   L=[mm(g,int(op),L[i:i+2]) for i in range(0,len(L),2)]
   z=(z[::2]&z[1::2]) if op==0 else (z[::2]|z[1::2])
  R=g.arrays(L);assert R[3][0]==2*int(z[0]);r.append(R)
 assert r[0][3][0]+r[1][3][0]==2
 return r
def arity(rng,k,D,fold):
 g=Graph(3)
 def rec(d):
  if d==0 or (d<D and rng.random()<.12):return g.leaf(int(rng.integers(3)))
  children=[rec(d-1) for _ in range(k)];return mm(g,int(rng.integers(2)),children,fold)
 o=rec(D);return g.arrays([o])
def game(kind,rng,n):
 N,K,gravity=(3,3,False) if kind=='ttt' else (4,3,True)
 lines=[tuple((r+i*dr)*N+c+i*dc for i in range(K)) for r in range(N) for c in range(N) for dr,dc in ((0,1),(1,0),(1,1),(1,-1)) if 0<=r+(K-1)*dr<N and 0<=c+(K-1)*dc<N]
 def term(b):
  for line in lines:
   if b[line[0]] and all(b[j]==b[line[0]] for j in line):return 2 if b[line[0]]==1 else 0
  return 1 if all(b) else None
 def moves(b):return [i for i in range(N*N) if not b[i] and (not gravity or i//N==N-1 or b[i+N])]
 def play(b,i,p):return b[:i]+(p,)+b[i+1:]
 @functools.lru_cache(None)
 def oracle(b,p):
  v=term(b);return v if v is not None else (max if p==1 else min)(oracle(play(b,i,p),3-p) for i in moves(b))
 rows=[];seen=set()
 while len(rows)<n:
  b=(0,)*(N*N);p=1
  for _ in range(int(rng.integers(2,6) if kind=='ttt' else rng.integers(7,12))):
   if term(b) is not None:break
   b=play(b,int(rng.choice(moves(b))),p);p=3-p
  if term(b) is not None or b in seen or len(moves(b))<2:continue
  vals=np.array([oracle(play(b,i,p),3-p) for i in moves(b)])
  if len(set(vals))<2:continue # exact move discrimination rather than all moves optimal
  seen.add(b);g=Graph(3)
  @functools.lru_cache(None)
  def build(b,p):
   v=term(b)
   if v is not None:return g.leaf(v)
   return mm(g,int(p==1),[build(play(b,i,p),3-p) for i in moves(b)],True)
  outs=[build(play(b,i,p),3-p) for i in moves(b)];R=g.arrays(outs);assert np.array_equal(R[3],vals);rows.append((R,p,b))
 return rows
def flow(rng,n):
 # x_i <- x_i union (x_j intersect mask), simultaneous rounds until fixed.
 base=rng.integers(4,size=n);edges=[(i,int(rng.integers(n)),int(rng.integers(1,4))) for i in range(n) for _ in range(2)]
 # Independent reference worklist.
 final=base.copy()
 for _ in range(2*n+1):
  old=final.copy()
  for i,j,m in edges:final[i]|=final[j]&m
  if np.array_equal(old,final):break
 else:raise AssertionError('closure failed')
 g=Graph(4);L=[g.leaf(int(v)) for v in base];masks=[g.leaf(i) for i in range(4)]
 def ag(k,a,b):return g.gate(k,[a,b],lambda x:x[0]&x[1] if k==0 else x[0]|x[1])
 for rounds in range(1,2*n+2):
  Q=L[:]
  for i,j,m in edges:Q[i]=ag(1,Q[i],ag(0,L[j],masks[m]))
  if all(g.values[a]==g.values[b] for a,b in zip(Q,L)):L=Q;break
  L=Q
 R=g.arrays(L);assert np.array_equal(final,R[3]);return R,rounds
def bank(kind,n,seed):
 rng=np.random.default_rng(seed)
 if kind=='qbf':return [(r,None) for _ in range(4 if n<16 else 2) for r in qbf(rng,n)]
 if kind.startswith('arity'):
  fold=kind.endswith('fold');k=n;D={3:6,4:5,8:4}[k]
  return [(arity(rng,k,D,fold),None) for _ in range(32)]
 if kind in ('ttt','connect3'):return [(r,(p,b)) for r,p,b in game(kind,rng,32)]
 return [(r,rounds) for r,rounds in [flow(rng,n) for _ in range(16)]]
SPECS=[('qbf',8),('qbf',12),('qbf',16),('arity-direct',3),('arity-fold',3),('arity-direct',4),('arity-fold',4),('arity-direct',8),('arity-fold',8),('ttt',0),('connect3',0),('flow',8),('flow',32),('flow',128)]
def main(a):
 kind,n=SPECS[a.spec];r=json.loads(Path(a.policy).read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};rows=bank(kind,n,33901+n);out=[];h=hashlib.sha256()
 for (ch,x,o,y,D),extra in rows:
  p=execute(w,ch,x,o,2*(D+1))[0];g=p.argmax(1);q=p[np.arange(len(y)),y];G=int(np.array_equal(g,y));extra_out={}
  if kind in ('ttt','connect3'):
   turn,b=extra;pred=int(np.argmax(g) if turn==1 else np.argmin(g));extra_out['optimal_move']=int(y[pred]==(max(y) if turn==1 else min(y)))
  if kind=='flow':extra_out['rounds']=extra
  for z in (ch,x,o,y):h.update(z.tobytes())
  out.append(dict(n=len(y),nodes=len(ch),depth=D,exact=float(q.mean()),greedy=int((g==y).sum()),all=G,**extra_out))
 d=dict(spec=a.spec,kind=kind,size=n,seed=r['seed'],mode=r['mode'],bank_sha256=h.hexdigest(),rows=out);Path(a.out).write_text(json.dumps(d)+'\n');print(kind,n,r['seed'],r['mode'],sum(z['all'] for z in out),len(out),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--spec',type=int,required=True);p.add_argument('--policy',required=True);p.add_argument('--out',required=True);main(p.parse_args())
