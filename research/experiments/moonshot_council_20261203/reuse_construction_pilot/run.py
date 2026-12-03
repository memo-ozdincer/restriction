import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time,json,itertools,hashlib,gzip
from pathlib import Path
import numpy as np
import qiskit
from qiskit.synthesis import synth_cnot_count_full_pmh
P=Path(__file__).resolve().parent;SRC=P.parents[1]/'standard_discovery_20261203/circuits';sys.path.insert(0,str(SRC));import alpha_access as base
A=list(itertools.permutations(range(8),2));I=np.eye(8,dtype=np.uint8)
def invert(x):
 n=len(x);r=x.copy();v=np.eye(n,dtype=np.uint8)
 for c in range(n):
  z=np.flatnonzero(r[c:,c])
  if not len(z):return None
  k=c+z[0];r[[c,k]]=r[[k,c]];v[[c,k]]=v[[k,c]]
  for j in np.flatnonzero(r[:,c]):
   if j!=c:r[j]^=r[c];v[j]^=v[c]
 assert np.array_equal(r,np.eye(n,dtype=np.uint8))
 return v
def trans(x,k):return x if k==0 else invert(x) if k==1 else x.T if k==2 else invert(x).T
def frame(x,k,p):
 ix=np.argsort(p);return trans(x,k)[np.ix_(ix,ix)]
def back(seq,k,p):
 ix=np.argsort(p);a=[(int(ix[i]),int(ix[j])) for i,j in seq]
 if k in (1,2):a=a[::-1]
 if k in (2,3):a=[(j,i) for i,j in a]
 return a
def verify(mat,seq,all_inputs=False):
 # independent scalar basis-column output replay, mathematically sufficient for linear circuits.
 n=len(mat);ys=[sum(int(mat[i,j])<<i for i in range(n)) for j in range(n)]
 for i,j in seq:
  assert 0<=i<n and 0<=j<n and i!=j
  ys=[x^(((x>>i)&1)<<j) for x in ys]
 assert ys==[1<<i for i in range(n)]
 if all_inputs:
  inputs=np.arange(1<<n);x=((inputs[:,None]>>np.arange(n))&1).astype(np.uint8);y=(x@mat.T)&1
  for i,j in seq:y[:,j]^=y[:,i]
  assert np.array_equal(x,y)
def greedy(w,mat):
 cur=np.array(mat,np.uint8);n=len(cur);seq=[[] for _ in cur];seen=[set() for _ in cur];status=['active']*n;memo={};calls=unique=0
 for tick in range(100):
  ids=[];keys=[]
  for i in range(n):
   if status[i]!='active':continue
   x=cur[i]
   if np.array_equal(x,I):status[i]='solved';continue
   k=x.tobytes()
   if k in seen[i]:status[i]='cycle';continue
   seen[i].add(k);ids.append(i);keys.append(k)
  if not ids:break
  calls+=len(ids);miss={k:cur[i] for i,k in zip(ids,keys) if k not in memo};unique+=len(miss)
  if miss:
   z=base.forward(w,np.array(list(miss.values())).reshape(len(miss),64).astype('f'));memo.update(zip(miss,z.argmax(1).tolist()))
  for i,k in zip(ids,keys):
   a=A[memo[k]];cur[i,a[1]]^=cur[i,a[0]];seq[i].append(a)
 for i in range(n):
  if status[i]=='active':status[i]='solved' if np.array_equal(cur[i],I) else 'timeout'
 return seq,status,calls,unique
def pmh(mat):
 c=synth_cnot_count_full_pmh(mat.astype(bool),section_size=None);seq=[]
 for ins in c.data:
  assert ins.operation.name=='cx';seq.append(tuple(c.find_bit(q).index for q in ins.qubits))
 return seq[::-1]
def pivot_rows(m,c,k):
 # lexicographically first independent remaining row patterns
 basis={};selected=[]
 for r in range(c,len(m)):
  x=sum(int(m[r,c+j])<<j for j in range(k));y=x
  while y:
   b=y.bit_length()-1
   if b in basis:y^=basis[b]
   else:basis[b]=y;selected.append(r);break
  if len(selected)==k:break
 assert len(selected)==k
 return selected
def prep(m,c,k):
 # place selected rows at fixed positions, maintaining exactly chosen order.
 selected=pivot_rows(m,c,k);curmap=list(range(len(m)));seq=[]
 for j,r in enumerate(selected):
  i=c+j;z=curmap.index(r);assert z>=c
  if i==z:continue
  for a,b in ((i,z),(z,i),(i,z)):m[b]^=m[a];seq.append((a,b))
  curmap[i],curmap[z]=curmap[z],curmap[i]
 b=m[c:c+k,c:c+k].copy();assert invert(b) is not None
 return seq,b,selected
def clear(m,c,k,dedup=True):
 assert np.array_equal(m[c:c+k,c:c+k],np.eye(k,dtype=np.uint8))
 seq=[];dups=0;rep={}
 if dedup:
  for j in range(c+k,len(m)):
   x=m[j,c:c+k].tobytes()
   if not m[j,c:c+k].any():continue
   if x in rep:i=rep[x];m[j]^=m[i];seq.append((i,j));dups+=1
   else:rep[x]=j
 for j in range(len(m)):
  if c<=j<c+k:continue
  for t in np.flatnonzero(m[j,c:c+k]):
   i=c+int(t);m[j]^=m[i];seq.append((i,j))
 assert np.array_equal(m[:,:c+k],np.eye(len(m),dtype=np.uint8)[:,:c+k])
 return seq,dups
def gaussian(m):
 q=m.copy();seq=[]
 for c in range(len(m)):
  s,b,_=prep(q,c,1);seq+=s;z,_=clear(q,c,1,False);seq+=z
 assert np.array_equal(q,np.eye(len(m),dtype=np.uint8));return seq
def construction(w,mat,n):
 m=mat.copy();nrows=len(m);records=[dict(overhead=[],learned=[],local_pmh1=[],local_pmh4=[],blocks=[],failed=False) for _ in m];time_learn=time_pmh=time_sched=0.;calls=uniq=0
 for c in range(0,n,8):
  now=time.monotonic();local=[]
  for i,x in enumerate(m):
   s,b,p=prep(x,c,8);records[i]['overhead']+=s;local.append(b);records[i]['blocks'].append(dict(column=c,pivots=p,swap=s,matrix=b.tolist()))
   for k in ('learned','local_pmh1','local_pmh4'):records[i][k]+=s
  time_sched+=time.monotonic()-now
  port=[frame(x,k,range(8)) for x in local for k in range(4)];now=time.monotonic();g,status,l,u=greedy(w,port);time_learn+=time.monotonic()-now;calls+=l;uniq+=u;now=time.monotonic()
  cp=[pmh(x) for x in port];time_pmh+=time.monotonic()-now
  for i,x in enumerate(local):
   now=time.monotonic();row=records[i];bc=row['blocks'][-1];ls=[];ps=[]
   for j,k in enumerate(range(4)):
    a=i*4+j;p=back(cp[a],k,range(8));verify(x,p,True);ps.append(p)
    if status[a]=='solved':
     l=back(g[a],k,range(8));verify(x,l,True);ls.append(l)
    else:ls.append(None)
   b1=ps[0];b4=min(ps,key=len);l4=min((z for z in ls if z is not None),key=len,default=None)
   bc.update(learned_options=ls,learned_status=status[i*4:i*4+4],classical_options=ps)
   if l4 is None:row['failed']=True
   # Both inverse macro products must have identical effect on FULL matrix including off-block columns.
   pre=m[i].copy();classm=pre.copy();lm=pre.copy()
   for u,v in b4:classm[c+v]^=classm[c+u]
   for u,v in (l4 or []):lm[c+v]^=lm[c+u]
   if l4 is not None:assert np.array_equal(classm,lm)
   m[i]=classm;after,dups=clear(m[i],c,8);bc.update(clear=after,duplicates=dups)
   row['overhead']+=after
   for k,s in [('learned',l4),('local_pmh1',b1),('local_pmh4',b4)]:
    if s is not None:row[k]+=[(c+u,c+v) for u,v in s]+after
   time_sched+=time.monotonic()-now
 for i,row in enumerate(records):
  assert np.array_equal(m[i],np.eye(n,dtype=np.uint8))
  for k in ('learned','local_pmh1','local_pmh4'):
   if k=='learned' and row['failed']:continue
   verify(mat[i],row[k],n==8)
  row['lengths']={k:len(row[k]) if not (k=='learned' and row['failed']) else None for k in ('overhead','learned','local_pmh1','local_pmh4')}
 return records,dict(learned_calls=calls,unique_calls=uniq,learned_forward_seconds=time_learn,local_pmh_seconds=time_pmh,shared_schedule_verification_seconds=time_sched)
def run(n,mat,w):
 rng=np.random.default_rng(283099+n);t=time.monotonic();rows,timing=construction(w,mat,n);print('construction',n,len(mat),timing,flush=True)
 coords=[(0,tuple(range(n)))];seen=set(coords)
 while len(coords)<51:
  q=(int(rng.integers(4)),tuple(rng.permutation(n).tolist()))
  if q not in seen:coords.append(q);seen.add(q)
 pt=0.;gt=0.
 for i,x in enumerate(mat):
  now=time.monotonic();gs=gaussian(x);gt+=time.monotonic()-now;verify(x,gs,n==8);rows[i]['gaussian']=gs;rows[i]['lengths']['gaussian']=len(gs)
  ls=[];ps=[]
  for k,p in coords:
   now=time.monotonic();a=back(pmh(frame(x,k,p)),k,p);pt+=time.monotonic()-now;verify(x,a,n==8);ls.append(len(a));ps.append(a)
  j=1+int(np.argmin(ls[1:]));rows[i]['global_pmh_lengths']=ls;rows[i]['global_pmh1']=ps[0];rows[i]['global_pmh50']=ps[j];rows[i]['lengths']['global_pmh1']=ls[0];rows[i]['lengths']['global_pmh50']=ls[j];rows[i]['root']=x.tolist()
 fields=list(rows[0]['lengths']);summ={k:dict(solved=sum(r['lengths'][k] is not None for r in rows),mean=float(np.mean([r['lengths'][k] for r in rows if r['lengths'][k] is not None]))) for k in fields}
 v=[r for r in rows if not r['failed']]
 for k in ('local_pmh1','local_pmh4','global_pmh1','global_pmh50','gaussian'):
  summ[f'learned_vs_{k}']=dict(better=sum(r['lengths']['learned']<r['lengths'][k] for r in v),equal=sum(r['lengths']['learned']==r['lengths'][k] for r in v),worse=sum(r['lengths']['learned']>r['lengths'][k] for r in v))
 tmeta=dict(**timing,global_pmh1_plus50_candidates=len(mat)*51,global_pmh_seconds=pt,gaussian_seconds=gt,entire_seconds=time.monotonic()-t)
 print(n,summ,tmeta,flush=True)
 with gzip.GzipFile(P/f'raw{n}.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(coords=coords,rows=rows),separators=(',',':')).encode())
 return dict(n=n,instances=len(mat),summary=summ,timing=tmeta)
if __name__=='__main__':
 w,meta=base.read_checkpoint(base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl',8);w=w['pi'];rng=np.random.default_rng(283012);results=[]
 for n in (8,16,32,64):
  if n==8:mat=np.stack([np.load(base.R/f'Gold Matrices/Card_8/matrix_{i:03}.npy',allow_pickle=False).astype(np.uint8) for i in range(100)])
  else:
   buf=[]
   while len(buf)<32:
    a=rng.integers(0,2,(n,n),dtype=np.uint8)
    if invert(a) is not None:buf.append(a)
   mat=np.array(buf)
  results.append(run(n,mat,w));(P/'results.json').write_text(json.dumps(dict(model=meta,revision='d7107c5b3aee45b0d807260dca3f27dcb3b9a6a3',qiskit=qiskit.__version__,panels=results),indent=2))
