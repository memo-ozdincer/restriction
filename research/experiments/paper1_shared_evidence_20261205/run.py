"""Frozen archive evaluation; no new policy generation. Source algorithms transcribed from prior run/staged/packed and checked against archived sums."""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
import json,gzip,time,subprocess,sys,collections,math
from pathlib import Path
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import lil_matrix
P=Path(__file__).resolve().parent; E=P.parent
sys.path.insert(0,str(E/'paper1_postcompile_prune_20261203'))
from packed import bound
def load(p):return json.load(gzip.open(p,'rt'))
def inv(x):
 r=x.copy();n=len(r);t=np.eye(n,dtype=np.uint8)
 for c in range(n):
  k=c+np.flatnonzero(r[c:,c])[0];r[[c,k]]=r[[k,c]];t[[c,k]]=t[[k,c]]
  for j in range(n):
   if j!=c and r[j,c]:r[j]^=r[c];t[j]^=t[c]
 assert np.array_equal(r,np.eye(n));return t
def orient(x,k,p):
 z=x if k==0 else inv(x) if k==1 else x.T if k==2 else inv(x).T
 q=np.argsort(p);return z[np.ix_(q,q)]
def dynamic(x):
 m=x.copy();n=len(m);a=list(range(n));l=[];r=[]
 while len(a)>8:
  cw=m.sum(axis=0,dtype=int);cost=m.sum(axis=1,dtype=int)+cw-2
  for j in np.where(np.diag(m)==0)[0]:
   q=int(np.flatnonzero(m[:,j])[0]);cost[j]=int((m[q]^m[j]).sum())+int(cw[j])
  j=int(np.argmin(cost))
  if not m[j,j]:
   q=int(np.flatnonzero(m[:,j])[0]);l.append((a[q],a[j]));m[j]^=m[q]
  for i in np.flatnonzero(m[:,j]):
   if i!=j:l.append((a[j],a[i]));m[i]^=m[j]
  for i in np.flatnonzero(m[j]):
   if i!=j:r.append((a[i],a[j]));m[:,i]^=m[:,j]
  a.pop(j);m=np.delete(np.delete(m,j,0),j,1)
 return l,m,r[::-1],a
def framebank(n):
 rng=np.random.default_rng(728039+n);c=[(0,list(range(n)))]
 while len(c)<50:
  f=int(rng.integers(4)),rng.permutation(n).tolist()
  if f not in c:c.append(f)
 return c
def split(seq):
 chunks=[];chunk=[];used=set()
 for c,t in seq:
  pair={c,t}
  if len(used|pair)>8:chunks.append(chunk);chunk=[];used=set()
  chunk.append((c,t));used|=pair
 if chunk:chunks.append(chunk)
 return chunks
def key(c):
 w=sorted({i for g in c for i in g});mp={i:j for j,i in enumerate(w)}
 return len(w),tuple(8*mp[a]+mp[b] for a,b in c)
def mc(m):
 def dr(m):
  rows=np.packbits(m,axis=1,bitorder='little').ravel().tolist();b=[1<<i for i in range(8)]
  d=[x^y for x,y in zip(rows,b) if x!=y];return len(d)+(len(set(d)-set(rows)-set(b))+1)//2
 return max(dr(m),dr(m.T))
def verify(x,seq):
 r=[sum(int(v)<<j for j,v in enumerate(row)) for row in x];n=len(r)
 for a in seq:
  c,t=divmod(a,n);assert c!=t;r[t]^=r[c]
 assert r==[1<<i for i in range(n)]
class Compiler:
 def __init__(self):
  self.exe=P/'compiler';subprocess.run(['c++','-O3','-std=c++17','-DLOCAL_WIDTH=5',str(E/'consequence_circuit/windows.cpp'),'-o',str(self.exe)],check=True)
  self.p=subprocess.Popen([str(self.exe),'--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True);assert self.p.stdout.readline().strip()=='READY'
 def query(self,k):
  n,s=k;ts=time.perf_counter();self.p.stdin.write(' '.join(map(str,[8,1,len(s),*s]))+'\n');self.p.stdin.flush();o=json.loads(self.p.stdout.readline())['seq']
  if any(a//8>=n or a%8>=n for a in o):o=s
  dt=time.perf_counter()-ts;assert len(o)<=len(s)
  # exact equivalence check (both sequences reduce the same padded map)
  def mat(s):
   r=[1<<i for i in range(8)]
   for a in s[::-1]:c,t=divmod(a,8);r[t]^=r[c]
   return r
  assert mat(o)==mat(s)
  return len(o),dt
def build(root,old,co):
 x=np.array(root['x'],np.uint8);n=len(x);actions=[];cost=[];weights=[];lower=[];deltas=[];requirements=[];valid=[];scores=[];keys={};kmeta=[];prep=time.perf_counter()
 for j,(k,p) in enumerate(framebank(n)):
  l,m,r,_=dynamic(orient(x,k,p));req=collections.Counter();base=0
  for c in split(l)+split(r):
   q=key(c);b=bound([8*a+t for a,t in [divmod(z,8) for z in q[1]]],8)
   if q not in keys:
    aid=len(actions);keys[q]=aid;v,dt=co.query(q);assert v>=b
    actions.append(('chunk',aid));cost.append(dt);weights.append(1);deltas.append(v-b);kmeta.append([q[0],list(q[1]),b,v,dt])
   aid=keys[q];req[aid]+=1;base+=b
  assert base+mc(m)==old['known_lower'][j]
  outer=base+sum(deltas[a]*cnt for a,cnt in req.items());assert outer+mc(m)==old['tightened'][j]
  seq=old['full_sequences'][j];ok=seq is not None;score=len(seq) if ok else None
  if ok:verify(x,seq);assert score>=outer+mc(m)
  aid=len(actions);actions.append(('residual',j));cost.append(old['inner_time'][j]+old['raw_calls'][j]*(.365/3162));weights.append(old['raw_calls'][j]);deltas.append(score-outer-mc(m) if ok else 0)
  req[aid]=1;requirements.append(dict(req));lower.append(base+mc(m));valid.append(ok);scores.append(score)
 return dict(name=root['name'],width=n,actions=actions,cost=cost,weights=weights,deltas=deltas,req=requirements,lower=lower,valid=valid,scores=scores,key_meta=kmeta,prep_recover_time=time.perf_counter()-prep)
def totals(d,seen):
 return dict(actions=len(seen),chunks=sum(d['actions'][a][0]=='chunk' for a in seen),residuals=sum(d['actions'][a][0]=='residual' for a in seen),logical=sum(d['weights'][a] for a in seen if d['actions'][a][0]=='residual'),proxy=sum(d['cost'][a] for a in seen))
def evaluate(d,k,mode):
 seen=set();done=set();bad=set();trace=[];rids=[next(a for a in r if d['actions'][a][0]=='residual') for r in d['req']]
 def lb(j):return d['lower'][j]+sum(d['deltas'][a]*v for a,v in d['req'][j].items() if a in seen)
 def fetch(a):
  if a not in seen:seen.add(a);trace.append(a)
 while True:
  for j,r in enumerate(d['req']):
   if j in done or j in bad:continue
   if rids[j] in seen and not d['valid'][j]:bad.add(j)
   elif set(r)<=seen:done.add(j);assert lb(j)==d['scores'][j]
  ranked=sorted((d['scores'][j],j) for j in done)
  pending=sorted((lb(j),j) for j in range(50) if j not in done|bad)
  if not pending or len(ranked)>=k and pending[0]>=ranked[k-1]:break
  j=pending[0][1];a=rids[j];missing=[x for x in d['req'][j] if x not in seen]
  if mode=='outer':
   for x in missing:
    if x!=a:fetch(x)
   if all(x in seen for x in missing if x!=a) and a not in seen and len(missing)==1:fetch(a)
  elif mode=='residual':
   if a not in seen:fetch(a)
   else:
    for x in missing:fetch(x)
  elif mode=='shared':
   # Prioritize shared exact operations among candidates who can still compete. No score/delta/cost outcomes used.
   active=[q for key,q in pending if len(ranked)<k or (key,q)<ranked[k-1]]
   counts=collections.Counter(x for q in active for x in d['req'][q] if x not in seen)
   if a not in seen:fetch(a)
   else:fetch(max(missing,key=lambda x:(counts[x],-x)))
  else:raise ValueError(mode)
  if len(trace)>len(d['actions']):raise AssertionError('loop')
 expected=sorted((v,j) for j,v in enumerate(d['scores']) if v is not None)[:k];assert ranked[:k]==expected
 return totals(d,seen)|dict(ids=[j for _,j in expected],trace=trace)
def oracle(d,k,objective):
 winners=sorted((v,j) for j,v in enumerate(d['scores']) if v is not None)[:k];threshold,idx=winners[-1];win={j for _,j in winners};N=len(d['actions'])
 # Exclude losers using integer threshold with tie; for invalid residual action its observation proves ineligibility.
 rows=[];rhs=[];low=np.zeros(N)
 for j,r in enumerate(d['req']):
  if j in win:
   for a in r:low[a]=1
   continue
  need=threshold+int(j<idx)-d['lower'][j]
  if need<=0:continue
  z={a:d['deltas'][a]*v for a,v in r.items()}
  if not d['valid'][j]:z[next(a for a in r if d['actions'][a][0]=='residual')]=need
  rows.append(z);rhs.append(need)
 mat=lil_matrix((len(rows),N))
 for i,r in enumerate(rows):
  for a,v in r.items():mat[i,a]=v
 c=np.array(d['cost'] if objective=='time' else np.ones(N));c=c/max(c.mean(),1e-12)
 out=milp(c,integrality=np.ones(N),bounds=Bounds(low,np.ones(N)),constraints=LinearConstraint(mat.tocsr(),np.array(rhs),np.inf),options={'time_limit':30.,'mip_rel_gap':0.})
 if out.x is None:return dict(status=out.status,message=out.message)
 seen=set(map(int,np.flatnonzero(out.x>.5)));assert np.all(mat.tocsr()@(out.x>.5)>=np.array(rhs)-1e-9)
 for j in win:assert set(d['req'][j])<=seen
 return totals(d,seen)|dict(status=out.status,message=out.message,gap=getattr(out,'mip_gap',None),trace=sorted(seen))
def main():
 A=load(E/'selection_applications/dynamic.json.gz');B=load(E/'selection_applications/dynamic-64.json.gz')
 roots=[r for n in (16,32) for r in [r for r in A if r['n']==n and r['kind']=='published'][:6]]+B
 old=load(E/'paper1_postcompile_prune_20261203/staged.json.gz');co=Compiler();out=[]
 for r,o in zip(roots,old):
  assert r['name']==o['name']; d=build(r,o,co);res={}
  d['exhaustive']=totals(d,set(range(len(d['actions']))))
  d['raw_chunks']=sum(o['outer_chunks'])
  for k in (1,8):
   rr={m:evaluate(d,k,m) for m in ('outer','residual','shared')};rr.update({f'oracle_{v}':oracle(d,k,v) for v in ('time','count')});res[str(k)]=rr
  d['results']=res;out.append(d)
  print(r['name'],d['raw_chunks'],d['exhaustive']['chunks'],[(k,{m:round(v.get('proxy',0),4) for m,v in rr.items()}) for k,rr in res.items()],flush=True)
  with gzip.open(P/'results.json.gz','wt') as f:json.dump(out,f,separators=(',',':'))
 co.p.stdin.close();assert co.p.wait()==0
if __name__=='__main__':main()
