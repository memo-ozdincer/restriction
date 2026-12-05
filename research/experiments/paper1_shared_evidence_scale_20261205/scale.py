import os,sys,time,gzip,json,random,collections,subprocess,concurrent.futures
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
if (P/'shared.py').exists():from shared import orient,dynamic,split,key,mc,oracle,totals,verify
else:
 sys.path.insert(0,str(P.parent/'paper1_shared_evidence_20261205'));from run import orient,dynamic,split,key,mc,oracle,totals,verify
from packed import bound
# Generic extension of original archive best-first over variable portfolio length.
def evaluate(d,k,mode):
 seen=set();done=set();trace=[];R=d['req'];rids=[next(a for a in r if d['actions'][a][0]=='residual') for r in R]
 def lb(j):return d['lower'][j]+sum(d['deltas'][a]*v for a,v in R[j].items() if a in seen)
 def fetch(a):
  if a not in seen:seen.add(a);trace.append(a)
 while True:
  done={j for j,r in enumerate(R) if set(r)<=seen}
  rank=sorted((d['scores'][j],j) for j in done);pending=sorted((lb(j),j) for j in range(len(R)) if j not in done)
  if not pending or len(rank)>=k and pending[0]>=rank[k-1]:break
  j=pending[0][1];a=rids[j];missing=[x for x in R[j] if x not in seen]
  if mode=='outer':
   outer=[x for x in missing if x!=a]
   for x in outer or [a]:fetch(x)
  elif mode=='residual':
   for x in ([a] if a not in seen else missing):fetch(x)
  else:
   active=[q for b,q in pending if len(rank)<k or (b,q)<rank[k-1]]
   counts=collections.Counter(x for q in active for x in R[q] if x not in seen)
   fetch(a if a not in seen else max(missing,key=lambda x:(counts[x],-x)))
 expected=sorted((v,j) for j,v in enumerate(d['scores']))[:k];assert rank[:k]==expected
 return totals(d,seen)|dict(ids=[j for _,j in expected],trace=trace)
def mat(s,n):
 r=[1<<i for i in range(n)]
 for g in s:c,t=divmod(g,n);r[t]^=r[c]
 return r
def compiler_init():
 global co
 co=subprocess.Popen([str(P/'compiler'),'--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
 assert co.stdout.readline().strip()=='READY'
def call(q):
 n,s=q;ts=time.perf_counter();co.stdin.write(' '.join(map(str,[8,1,len(s),*s]))+'\n');co.stdin.flush();o=json.loads(co.stdout.readline())['seq']
 if any(a//8>=n or a%8>=n for a in o):o=s
 assert len(o)<=len(s) and mat(o,8)==mat(s,8)
 return list(o),time.perf_counter()-ts
def eliminate(m):
 r=m.copy();s=[];n=len(r)
 for j in range(n):
  if not r[j,j]:
   p=j+int(np.flatnonzero(r[j:,j])[0]);r[j]^=r[p];s.append(p*n+j)
  for i in np.flatnonzero(r[:,j]):
   if i!=j:r[i]^=r[j];s.append(j*n+int(i))
 assert np.array_equal(r,np.eye(n,dtype=np.uint8));return s
def gen(n,kind,seed):
 r=np.random.default_rng(seed);m=np.eye(n,dtype=np.uint8);gates=[]
 for i in range(n*(8 if kind=='dense' else 4)):
  a=int(r.integers(n))
  if kind=='local':b=(a+int(r.integers(1,5)))%n
  elif kind=='block':
   width=8;start=a//width*width;b=start+int(r.integers(width-1));b+=b>=a
  elif kind=='shallow':b=(a+2**int(r.integers(int(np.log2(n)))))%n
  else:b=int(r.integers(n-1));b+=b>=a
  m[b]^=m[a];gates.append(a*n+b)
 assert len(set(map(tuple,m)))==n
 return m,gates
def root(spec):
 n,kind,seed=spec;x,_=gen(n,kind,seed);rng=np.random.default_rng(seed+100000)
 actions=[];cost=[];weights=[];deltas=[];requirements=[];lower=[];scores=[];keys={};meta={};raw_chunks=0
 start=time.monotonic()
 for j in range(16):
  pre=time.perf_counter();k=0 if j==0 else int(rng.integers(4));p=list(range(n)) if j==0 else rng.permutation(n).tolist();ori=orient(x,k,p);l,m,r,active=dynamic(ori);parts=[];req=collections.Counter();base=0
  for seq in (l,r):
   out=[]
   for c in split(seq):
    raw_chunks+=1;q=key(c);b=bound(q[1],8);w=sorted({v for g in c for v in g})
    if q not in keys:
     aid=len(actions);keys[q]=aid;z,dt=call(q);actions.append(('chunk',aid));cost.append(dt);weights.append(1);deltas.append(len(z)-b);assert deltas[-1]>=0;meta[aid]=z
    aid=keys[q];req[aid]+=1;base+=b;out.extend([w[g//8]*n+w[g%8] for g in meta[aid]])
   parts.append(out)
  t=time.perf_counter();s=eliminate(m);z,_=call((8,tuple(s)));inner_dt=time.perf_counter()-t;verify(m,z);ib=mc(m);assert len(z)>=ib
  aid=len(actions);actions.append(('residual',j));cost.append(inner_dt);weights.append(len(s));deltas.append(len(z)-ib);req[aid]=1
  local=parts[0]+[active[g//8]*n+active[g%8] for g in z]+parts[1]
  q=np.argsort(p);gates=[(int(q[g//n]),int(q[g%n])) for g in local]
  if k in (1,2):gates=gates[::-1]
  if k in (2,3):gates=[(b,a) for a,b in gates]
  full=[a*n+b for a,b in gates];verify(x,full)
  requirements.append(dict(req));lower.append(base+ib);scores.append(len(full));assert scores[-1]==lower[-1]+sum(deltas[a]*v for a,v in req.items())
 d=dict(name=f'{n}-{kind}-{seed}',width=n,kind=kind,actions=actions,cost=cost,weights=weights,deltas=deltas,req=requirements,lower=lower,scores=scores,valid=[True]*16,raw_chunks=raw_chunks)
 # original oracle iterates over d.req, no hardcoded portfolio size.
 r={}
 for k in (1,8):
  r[str(k)]={m:evaluate(d,k,m) for m in ('outer','residual','shared')}
  for m in ('time','count'):r[str(k)]['oracle_'+m]=oracle(d,k,m)
 d['res']=r;d['exhaustive']=totals(d,set(range(len(actions))));d['elapsed']=time.monotonic()-start
 return d
if __name__=='__main__':
 workers=int(sys.argv[1]) if len(sys.argv)>1 else 8
 specs=[(n,kind,205120+i) for n in (16,32,64,128,256) for kind in ('local','block','shallow','dense') for i in range(5)]
 out=[]
 with concurrent.futures.ProcessPoolExecutor(max_workers=workers,initializer=compiler_init) as pool:
  for d in pool.map(root,specs):
   out.append(d);print(d['name'],d['elapsed'],d['raw_chunks'],d['exhaustive']['chunks'],flush=True)
   with gzip.open(P/'results.json.gz','wt') as f:json.dump(out,f,separators=(',',':'))
