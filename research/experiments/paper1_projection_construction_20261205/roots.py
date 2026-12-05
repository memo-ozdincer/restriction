import pathlib, json, hashlib, numpy as np, sys, time
from pyzx.linalg import Mat2
P=pathlib.Path(__file__).resolve().parent
repo=pathlib.Path('/tmp/cnotrl-research')
rng=np.random.default_rng(2026120512)
def apply(a,g,n):
 c,t=divmod(g,n);a[t]^=a[c]
def check(a,seq):
 b=a.copy()
 for g in seq:apply(b,int(g),len(b))
 assert np.array_equal(b,np.eye(len(b),dtype=np.uint8))
def invert(a):
 a=a.copy();v=np.eye(len(a),dtype=np.uint8)
 for i in range(len(a)):
  if not a[i,i]:
   q=i+np.flatnonzero(a[i:,i])[0];a[[i,q]]=a[[q,i]];v[[i,q]]=v[[q,i]]
  for j in range(len(a)):
   if i!=j and a[j,i]:a[j]^=a[i];v[j]^=v[i]
 return v
def pack(a):return sum(int(b)<<i for i,b in enumerate(a.ravel()))
def candidates(a):
 start=time.monotonic();n=len(a);arr=[]
 for k in range(4):
  z=[a,invert(a),a.T,invert(a).T][k]
  for r in range(12):
   p=np.arange(n) if r==0 else rng.permutation(n)
   q=z[np.ix_(p,p)]
   gates=Mat2(q.tolist()).to_cnots(optimize=True)
   x=[(int(p[g.target]),int(p[g.control])) for g in gates]
   if k in (1,2):x.reverse()
   if k in (2,3):x=[(t,c) for c,t in x]
   x=[n*c+t for c,t in x];check(a,x);arr.append(x)
   if len(arr)==1:direct_s=time.monotonic()-start
 return min(arr,key=len),arr[0],time.monotonic()-start,direct_s
def main():
 roots=[]
 for n in (7,8):
  for kind in ('Rare','Medium','Overcooked'):
   for j in range(24,36):
    p=repo/'data'/'Input'/str(n)/kind/f'test_{j}.txt';raw=p.read_bytes();a=np.array([[int(x) for x in ln.split()] for ln in raw.decode().splitlines() if ln.strip()],dtype=np.uint8)
    assert a.shape==(n,n);seq,direct,sec,direct_s=candidates(a);roots.append(dict(n=n,direct=direct,best48_seconds=sec,direct_seconds=direct_s,id=f'{n}-{kind}-{j}',matrix=pack(a),upper=seq,source=str(p),source_sha=hashlib.sha256(raw).hexdigest()))
  for length in (8,12,16):
   for j in range(4):
    a=np.eye(n,dtype=np.uint8);w=[]
    for _ in range(length):
      c,t=rng.choice(n,2,replace=False);g=int(n*c+t);w.append(g);apply(a,g,n)
    seq,direct,sec,direct_s=candidates(a);check(a,seq);roots.append(dict(n=n,known_generating_upper=w[::-1],direct=direct,best48_seconds=sec,direct_seconds=direct_s,id=f'{n}-synthetic-{length}-{j}',matrix=pack(a),upper=seq,generating=w))
 (P/'roots.json').write_text(json.dumps(roots,indent=1)+'\n')
 with (P/'roots.txt').open('w') as f:
  for r in roots:f.write(' '.join(map(str,[r['n'],r['id'],r['matrix'],len(r['upper']),*r['upper']]))+'\n')
 print('roots',len(roots))
if __name__=='__main__':main()
