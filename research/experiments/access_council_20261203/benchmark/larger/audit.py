import json,gzip,statistics,itertools,collections
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;d=json.load(open(P/'L_inputs.json'));A=[tuple(x) for x in d['actions']];AI={x:i for i,x in enumerate(A)};F=d['frames']
def inv(x):
 x=x.copy();v=np.eye(6,dtype=np.uint8)
 for c in range(6):
  j=c+np.flatnonzero(x[c:,c])[0];x[[j,c]]=x[[c,j]];v[[j,c]]=v[[c,j]]
  for j in np.flatnonzero(x[:,c]):
   if j!=c:x[j]^=x[c];v[j]^=v[c]
 return v
def back(seq,k,p):
 z=[(p[A[a][0]],p[A[a][1]]) for a in seq]
 if k in (1,2):z.reverse()
 if k in (2,3):z=[(j,i) for i,j in z]
 return [AI[x] for x in z]
def replay(mat,seq):
 # Evaluate all Boolean inputs independently of search packed row states.
 x=((np.arange(64)[:,None]>>np.arange(6))&1).astype(np.uint8);y=(x@mat.T)&1
 for a in seq:i,j=A[a];y[:,j]^=y[:,i]
 return np.array_equal(x,y)
def rank(a):
 x=a.copy();r=0
 for j in range(x.shape[1]):
  ii=np.flatnonzero(x[r:,j])
  if len(ii):
   k=r+ii[0];x[[r,k]]=x[[k,r]]
   for z in np.flatnonzero(x[r+1:,j])+r+1:x[z]^=x[r]
   r+=1
 return r
rows=[]
for f in sorted((P/'L_runs').glob('*.json.gz')):
 q=json.load(gzip.open(f));m=np.array(q['root'],np.uint8);assert replay(m,q['incumbent']);fr=[]
 for k,p in F:
  z=m if k==0 else inv(m) if k==1 else m.T if k==2 else inv(m).T;fr.append(z[np.ix_(p,p)])
 for r in q['initial']['raw']:
  if r['status']=='solved':assert replay(fr[r['f']],r['tail']) and replay(m,back(r['tail'],*F[r['f']]))
 rr=dict(id=q['id'],incumbent=len(q['incumbent']),cut_rank_lower_bound=sum(rank(m[:i,i:])+rank(m[i:,:i]) for i in range(1,6)),arms={})
 for k,a in q['arms'].items():
  assert replay(m,a['best']);counts=collections.Counter();calls=forced=0
  for r in a['raw']:
   counts[r['status']]+=1;calls+=len(r['tail']);forced+=len(r['prefix'])
   if r['status']=='solved':
    z=r['prefix']+r['tail'];assert replay(fr[r['f']],z) and replay(m,back(z,*F[r['f']])) and r['seq']==back(z,*F[r['f']]) and r['total']==len(z)
  assert calls==a['calls'] and forced==a['forced']
  rr['arms'][k]=dict(counts=counts,calls=calls,forced=forced)
 rows.append(rr)
assert len(rows)==100
out=dict(rows=rows,summary=dict(roots=100,mean_cut_rank_lower_bound=statistics.mean(r['cut_rank_lower_bound'] for r in rows),exact_at_bound=sum(r['cut_rank_lower_bound']==r['incumbent'] for r in rows),counts={k:{s:sum(r['arms'][k]['counts'][s] for r in rows) for s in ('solved','bound','cycle','budget')} for k in ('static','prefix','late')}))
(P/'audit.json').write_text(json.dumps(out,indent=2));print(out['summary'])
