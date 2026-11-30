"""Verify internal-node trajectories of other successful domains without task generators."""
import functools,json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
def op(d,k,a,b):
 if d=='minimax':return min(a,b) if k==0 else max(a,b)
 if d=='sets':
  A={i for i in (0,1) if a&(1<<i)};B={i for i in (0,1) if b&(1<<i)};return sum(1<<i for i in (A&B if k==0 else A|B))
 if d=='rps':return [[0,1,0],[1,1,2],[0,2,2]][a][b]
def graph(d,rng,n=8,gates=100):
 C,K=(3,2) if d=='minimax' else (4,2) if d=='sets' else (3,1)
 ch=[(-1,-1)]*n;tags=[-1]*n
 for i in range(gates):
  a,b=rng.integers(len(ch),size=2);ch.append((int(a),int(b)));tags.append(int(rng.integers(K)))
 ch=np.array(ch);tags=np.array(tags);v=rng.integers(C,size=(128,n))
 # Input is assembled before oracle, entirely from leaf values and operator tags.
 x=np.zeros((len(v),len(ch),C+K),'f');x[:,:n,:C]=np.eye(C)[v];x[:,n:,C:]=np.eye(K)[tags[n:]]
 y=np.empty((len(v),len(ch)),int);y[:,:n]=v;dep=np.zeros(len(ch),int)
 for i,(a,b) in enumerate(ch[n:],n):
  y[:,i]=[op(d,tags[i],int(u),int(w)) for u,w in zip(y[:,a],y[:,b])];dep[i]=1+max(dep[a],dep[b])
 return ch,x,y,dep
def run(w,ch,x,y,D):
 h=np.zeros((*x.shape[:2],len(w['bias'])),'f');ix=np.flatnonzero(ch[:,0]>=0);a,b=ch[ix].T;bx=x@w['obs']+w['bias'];hist=[]
 for t in range(1,2*(D+1)+1):
  l=np.zeros_like(h);l[:,ix]=h[:,a]+h[:,b];h=np.tanh(h@w['self']+l@w['left']+bx);z=h@w['out']+w['ob'];p=np.exp(z-z.max(-1,keepdims=True));p/=p.sum(-1,keepdims=True);g=p.argmax(-1)
  hist.append(dict(tick=t,gate_correct=int((g[:,ix]==y[:,ix]).sum()),root_correct=int((g[:,-1]==y[:,-1]).sum()),example_true=y[0].tolist(),example_pred=g[0].tolist()))
 return g,hist
def main():
 R=[]
 for d in ('minimax','sets','rps'):
  path=ROOT.parent/('noise_composition_discovery' if d=='minimax' else 'noise_composition_extensions')/'results'
  for m in ('fixed','noise30'):
   for s in (42,43,44):
    f=path/f'{d}-{s}-{m}.json';r=json.loads(f.read_text());w={k:np.asarray(v,'f') for k,v in r['weights'].items()};rng=np.random.default_rng(710201);rows=[]
    for j in range(8):
     ch,x,y,dep=graph(d,rng);g,hist=run(w,ch,x,y,int(dep.max()));row=dict(graph=j,depth=int(dep.max()),gate_correct=int((g[:,8:]==y[:,8:]).sum()),gate_count=int(y[:,8:].size),all_correct=int((g[:,8:]==y[:,8:]).all(1).sum()),n=len(y),bank_sha256=hashlib.sha256(ch.tobytes()+x.tobytes()+y.tobytes()).hexdigest())
     if j==0:row.update(trace=hist,children=ch.tolist(),truth=y[0].tolist())
     rows.append(row)
    R.append(dict(domain=d,mode=m,seed=s,rows=rows));print(d,m,s,sum(v['gate_correct'] for v in rows),sum(v['gate_count'] for v in rows),sum(v['all_correct'] for v in rows),flush=True)
 (ROOT/'other_domains.json').write_text(json.dumps(R,indent=2)+'\n')
if __name__=='__main__':main()
