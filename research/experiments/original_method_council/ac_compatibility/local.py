import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1'
import sys,json,hashlib
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
P=Path(__file__).resolve().parent;AC=P.parent.parent/'revival_ac';sys.path.insert(0,str(AC));import train as b

def main():
 b.ST,b.T,b.L=b.graph(11);b.F=b.encode(b.ST);b.D=b.multi_dist(b.T,np.flatnonzero(b.L==2));assert hashlib.sha256(b.T.tobytes()).hexdigest()==json.loads((AC/'results/bank.json').read_text())['transition_sha256'];ids={tuple(x.decode() for x in st):i for i,st in enumerate(b.ST)};g=b.L==2;N=len(b.ST);ix=np.flatnonzero(b.T.ravel()>=0);rid=ix//b.A;col=b.T.ravel()[ix];out=[]
 for se in json.loads((P/'results.json').read_text())['results']:
  rows=[r for r in se['rows'] if r['examples']];seed=se['seed']
  if not rows:continue
  for arm,file in [('common','common'),('ordinary','ordinary-then-ordinary'),('adaptive','adaptive-full-norm-then-ordinary')]:
   p=b.Policy(seed)
   with np.load(AC/'results'/f'seed{seed}-{file}.npz') as z:p.w=[z[f'w{i}'] for i in range(4)]
   prob=np.concatenate([p.probs(np.arange(i,min(i+8192,N))) for i in range(0,N,8192)]).astype(np.float64);prob/=prob.sum(1,keepdims=True);pm=csr_matrix((prob.ravel()[ix],(rid,col)),shape=(N,N));V=np.empty((65,N));V[0]=g
   for h in range(1,65):V[h]=pm@V[h-1];V[h,g]=1
   for r in rows:
    e=r['examples'][0];s=ids[tuple(e['state_a'])];h=64-e['seam'];v=s;trace=[];seen=set()
    while v not in seen and not g[v] and len(trace)<h:
     seen.add(v);a=int(prob[v].argmax());trace.append(dict(state=[x.decode() for x in b.ST[v]],action=a,p=float(prob[v,a])));v=int(b.T[v,a]);
    result=dict(seed=seed,arm=arm,root=r['root'],root_q=float(V[64,r['root']]),state=e['state_a'],distance=int(b.D[s]),remaining=h,state_q=float(V[h,s]),actions=[dict(a=a,p=float(prob[s,a]),next=[x.decode() for x in b.ST[w]],distance=int(b.D[w]),q=float(V[h-1,w])) for a,w in enumerate(b.T[s]) if w>=0],greedy=trace,greedy_end=[x.decode() for x in b.ST[v]],greedy_terminal=bool(g[v]));out.append(result)
    print(seed,arm,r['root'],result['distance'],result['root_q'],result['state_q'],[(a['a'],round(a['p'],5),a['distance']) for a in result['actions']],flush=True)
 (P/'local.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
