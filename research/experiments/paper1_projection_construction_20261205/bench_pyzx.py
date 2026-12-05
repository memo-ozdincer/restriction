"""Remote baseline timing on exactly the frozen local-staging frame bank."""
import json,pathlib, numpy as np, time
from pyzx.linalg import Mat2
P=pathlib.Path(__file__).resolve().parent
rng=np.random.default_rng(2026120512)
def invert(a):
 a=a.copy();v=np.eye(len(a),dtype=np.uint8)
 for i in range(len(a)):
  if not a[i,i]:
   q=i+np.flatnonzero(a[i:,i])[0];a[[i,q]]=a[[q,i]];v[[i,q]]=v[[q,i]]
  for j in range(len(a)):
   if i!=j and a[j,i]:a[j]^=a[i];v[j]^=v[i]
 return v
def run(a,frames):
 n=len(a);t0=time.monotonic();iv=invert(a);arr=[];direct_s=0
 for k,p in frames:
  z=[a,iv,a.T,iv.T][k];q=z[np.ix_(p,p)]
  gates=Mat2(q.tolist()).to_cnots(optimize=True)
  x=[(int(p[g.target]),int(p[g.control])) for g in gates]
  if k in (1,2):x.reverse()
  if k in (2,3):x=[(t,c) for c,t in x]
  x=[n*c+t for c,t in x];b=a.copy()
  for g in x:c,t=divmod(g,n);b[t]^=b[c]
  assert np.array_equal(b,np.eye(n,dtype=np.uint8));arr.append(x)
  if len(arr)==1:direct_s=time.monotonic()-t0
 return dict(best=min(arr,key=len),direct=arr[0],seconds=time.monotonic()-t0,direct_seconds=direct_s)
if __name__=='__main__':
 roots=json.loads((P/'roots.json').read_text())
 for r in roots:
  n=r['n'];a=np.array([[(r['matrix']>>(n*i+j))&1 for j in range(n)]for i in range(n)],dtype=np.uint8)
  if 'generating' in r:
   g=[]
   for _ in r['generating']:
    c,t=rng.choice(n,2,replace=False);g.append(int(n*c+t))
   assert g==r['generating']
  frames=[(k,np.arange(n) if j==0 else rng.permutation(n))for k in range(4)for j in range(12)]
  ans=run(a,frames)
  # compare exact quality and path in pinned source version
  ans.update(root=r['id'],same_best=ans['best']==r['upper'],same_direct=ans['direct']==r['direct'])
  print(json.dumps(ans),flush=True)
