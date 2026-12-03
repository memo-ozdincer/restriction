import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import sys,json,time,itertools,gzip
import numpy as np,qiskit
from qiskit.synthesis import synth_cnot_count_full_pmh
P=Path(__file__).resolve().parent;R=Path('/tmp/alpha-cnot-research')
def inv(x):
 r=x.copy();n=len(r);t=np.eye(n,dtype=np.uint8)
 for c in range(n):
  k=c+np.flatnonzero(r[c:,c])[0];r[[c,k]]=r[[k,c]];t[[c,k]]=t[[k,c]]
  for j in range(n):
   if j!=c and r[j,c]:r[j]^=r[c];t[j]^=t[c]
 assert np.array_equal(r,np.eye(n,dtype=np.uint8));return t
def trans(x,kind):return x if kind==0 else inv(x) if kind==1 else x.T if kind==2 else inv(x).T
def orient(x,k,p):q=np.argsort(p);return trans(x,k)[np.ix_(q,q)]
def back(seq,k,p):
 q=np.argsort(p);a=[(int(q[i]),int(q[j])) for i,j in seq]
 if k in (1,2):a=a[::-1]
 if k in (2,3):a=[(j,i) for i,j in a]
 return a
def verify(x,seq):
 n=len(x);xs=((np.arange(1<<n)[:,None]>>np.arange(n))&1).astype(np.uint8);ys=(xs@x.T)&1
 for i,j in seq:ys[:,j]^=ys[:,i]
 return np.array_equal(xs,ys)
def main():
 n=int(sys.argv[1]);t=time.time();d=json.load(open(P/f'{n}-summary.json'));coords=d['coords'];rows=[]
 for j in range(100):
  x=np.load(R/f'Gold Matrices/Card_{n}/matrix_{j:03}.npy',allow_pickle=False).astype(np.uint8);r=[]
  for k,p in coords:
   z=orient(x,k,p);c=synth_cnot_count_full_pmh(z.astype(bool),section_size=None);seq=[]
   for ins in c.data:
    assert ins.operation.name=='cx';seq.append(tuple(c.find_bit(q).index for q in ins.qubits))
   seq=back(seq[::-1],k,p);assert verify(x,seq);r.append(dict(length=len(seq),sequence=seq))
  rows.append(r)
 lens=np.array([[z['length'] for z in r] for r in rows]);s=dict(width=n,qiskit=qiskit.__version__,wall_seconds=time.time()-t,original_mean=float(lens[:,0].mean()),portfolio={str(K):float(lens[:,1:K+1].min(1).mean()) for K in (1,4,16,50)});(P/f'{n}-pmh.json').write_text(json.dumps(s,indent=2));print(s)
 with gzip.GzipFile(P/f'{n}-pmh_raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(rows,separators=(',',':')).encode())
if __name__=='__main__':main()
