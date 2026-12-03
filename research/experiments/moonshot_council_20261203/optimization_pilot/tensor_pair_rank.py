from pathlib import Path
import json,tarfile,hashlib,itertools,numpy as np
from fractions import Fraction as Q
P=Path(__file__).resolve().parent;arc=Path('/tmp/moonshot-cloudroom/schemes/4x4x4_rank48_seeds.tar.xz');PRIMES=(1009,1013,1019)
def rankmod(mat,p):
 a=mat.copy()%p;piv=[];r=0
 for j in range(a.shape[1]):
  x=np.flatnonzero(a[r:,j])
  if not len(x):continue
  i=r+int(x[0]);a[[r,i]]=a[[i,r]];a[r]=(a[r]*pow(int(a[r,j]),-1,p))%p;a[r+1:]=(a[r+1:]-a[r+1:,j,None]*a[r])%p;piv.append(i);r+=1
 return r
def matrix(terms,m0,m1,p):
 a=np.empty((48,16),np.int64);b=a.copy()
 for i,t in enumerate(terms):
  for out,m in ((a,m0),(b,m1)):
   for j,v in enumerate(t[m]):
    if v.denominator%p==0:return None
    out[i,j]=(v.numerator*pow(v.denominator,-1,p))%p
 return (a[:,:,None]*b[:,None,:]%p).reshape(48,256).T
def exact(terms,m0,m1):
 mat=[[t[m0][i]*t[m1][j] for t in terms] for i,j in itertools.product(range(16),repeat=2)];r=0
 for j in range(48):
  idx=next((i for i in range(r,256) if mat[i][j]),None)
  if idx is None:continue
  mat[r],mat[idx]=mat[idx],mat[r];x=mat[r][j];mat[r]=[v/x for v in mat[r]]
  for k in range(r+1,256):
   x=mat[k][j]
   if x:mat[k]=[a-x*b for a,b in zip(mat[k],mat[r])]
  r+=1
 return r
rows=[]
with tarfile.open(arc) as f:
 man=json.load(f.extractfile('4x4x4_rank48_seeds/manifest.json'))
 for rr in man['seeds']:
  if rr['field']!='Q':continue
  d=json.load(f.extractfile('4x4x4_rank48_seeds/'+rr['file']));terms=[tuple(tuple(Q(x) for x in vec) for vec in t) for t in zip(d['u'],d['v'],d['w'])];ranks=[]
  for a,b in ((0,1),(1,2),(2,0)):
   rank=0;tests=[]
   for p in PRIMES:
    mat=matrix(terms,a,b,p)
    if mat is None:continue
    rank=rankmod(mat,p);tests.append([p,rank])
    if rank==48:break
   if rank!=48:rank=exact(terms,a,b)
   ranks.append(dict(modes=[a,b],rank=rank,modular_lower_bounds=tests))
  rows.append(dict(file=rr['file'],family=rr['family'],ranks=ranks))
assert len(rows)==552
s=dict(n=len(rows),paired_full_all=sum(all(r['rank']==48 for r in x['ranks']) for x in rows),paired_deficient=sum(any(r['rank']<48 for r in x['ranks']) for x in rows),modular_primes=PRIMES)
(P/'tensor_pair_rank.json').write_text(json.dumps(dict(summary=s,rows=rows),indent=2));print(s,flush=True)
