import argparse,hashlib,json
from pathlib import Path
import numpy as np
import run
def causal_pair(rng,n):
 m=n//2;assign=(np.arange(2**n)[:,None]>>np.arange(n-1,-1,-1))&1
 js=np.array([rng.integers(i+1) for i in range(m)]);c=rng.integers(2,size=m);bad=js.copy();i=int(rng.integers(m-1));bad[i]=int(rng.integers(i+1,m));out=[]
 for deps in (js,bad):
  v=np.all(assign[:,1::2]==(assign[:,2*deps]^c),1);assert v.sum()==2**m
  g=run.Graph(3);L=[g.leaf(2*int(z)) for z in v];z=v.copy()
  for k in (np.arange(n)%2)[::-1]:
   L=[run.mm(g,int(k),L[i:i+2]) for i in range(0,len(L),2)];z=(z[::2]&z[1::2]) if k==0 else (z[::2]|z[1::2])
  R=g.arrays(L);assert R[3][0]==2*int(z[0]);out.append(R)
 assert out[0][3][0]==2 and out[1][3][0]==0
 return out
def flow(rng,n):
 base=rng.integers(4,size=n);edges=[(i,int(rng.integers(n)),int(rng.integers(1,4))) for i in range(n) for _ in range(2)];final=base.copy()
 for _ in range(2*n+1):
  old=final.copy()
  for i,j,m in edges:final[i]|=final[j]&m
  if np.array_equal(old,final):break
 g=run.Graph(4);L=[g.leaf(int(v)) for v in base];masks=[g.leaf(i) for i in range(4)]
 def ag(k,a,b):return g.gate(k,[a,b],lambda x:x[0]&x[1] if k==0 else x[0]|x[1])
 for rounds in range(n):
  Q=L[:]
  for i,j,m in edges:Q[i]=ag(1,Q[i],ag(0,L[j],masks[m]))
  prior=L;L=Q
 R=g.arrays(L+prior);assert np.array_equal(R[3][:n],final) and np.array_equal(R[3][n:],final);return R
SPECS=[('qbf',8),('qbf',12),('qbf',16),('flow',8),('flow',32),('flow',64)]
def main(a):
 k,n=SPECS[a.spec];rng=np.random.default_rng(73100+n);rows=[r for _ in range(8) for r in causal_pair(rng,n)] if k=='qbf' else [flow(rng,n) for _ in range(16)];r=json.loads(Path(a.policy).read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};E=[];h=hashlib.sha256()
 for ch,x,o,y,D in rows:
  p=run.execute(w,ch,x,o,2*(D+1))[0];g=p.argmax(1);q=p[np.arange(len(y)),y];z=dict(n=len(y),nodes=len(ch),depth=D,correct=int((g==y).sum()),all=int(np.array_equal(g,y)),expected=float(q.mean()))
  if k=='flow':z.update(stable=int(np.array_equal(g[:n],g[n:])),final_all=int(np.array_equal(g[:n],y[:n])))
  E.append(z)
  for v in (ch,x,o,y):h.update(v.tobytes())
 out=dict(kind=k,size=n,mode=r['mode'],seed=r['seed'],rows=E,bank_sha256=h.hexdigest());Path(a.out).write_text(json.dumps(out)+'\n');print(k,n,r['mode'],r['seed'],sum(z['all'] for z in E),len(E),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--spec',type=int,required=True);p.add_argument('--policy',required=True);p.add_argument('--out',required=True);main(p.parse_args())
