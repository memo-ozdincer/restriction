import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,hashlib,time
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
P=Path(__file__).resolve().parent; AC=P.parent.parent/'revival_ac';sys.path.insert(0,str(AC));import train as b
H=64;seed=43;BANK=AC/'results'
def main():
 t=time.monotonic();b.ST,b.T,b.L=b.graph(11);b.F=b.encode(b.ST);g=b.L==2;b.D=b.multi_dist(b.T,np.flatnonzero(g));sha=hashlib.sha256(b.T.tobytes()).hexdigest();assert sha==json.loads((BANK/'bank.json').read_text())['transition_sha256']
 roots=sorted(set(r['root'] for r in json.loads((BANK/'fixed_bank_seed43.json').read_text())['rows']));out=[];N=len(g);ix=np.flatnonzero(b.T.ravel()>=0);rid=ix//b.A;col=b.T.ravel()[ix];T=b.T.copy();T[T<0]=N
 def state(s):return [w.decode() for w in b.ST[s]]
 for arm,ckpt in [('common','common'),('ordinary','ordinary-then-ordinary'),('adaptive','adaptive-full-norm-then-ordinary')]:
  p=b.Policy(seed);f=BANK/f'seed{seed}-{ckpt}.npz'
  with np.load(f) as z:p.w=[z[f'w{i}'] for i in range(4)]
  prob=np.concatenate([p.probs(np.arange(i,min(i+8192,N))) for i in range(0,N,8192)]).astype(np.float64);prob/=prob.sum(1,keepdims=True);M=csr_matrix((prob.ravel()[ix],(rid,col)),shape=(N,N))
  V=np.zeros((3,H+1,N+1));V[:,0,:N]=g
  for h in range(1,H+1):
   for k in range(3):
    v=M@V[k,h-1,:N]
    if k:v=np.maximum(v,np.max(V[k-1,h-1,T],axis=1))
    v[g]=1.;V[k,h,:N]=v
  assert np.all(V[1:]>=V[:-1]-1e-9) and V.max()<1+1e-9
  rows=[]
  for r in roots:
   legal=np.flatnonzero(b.T[r]>=0);q=float(V[0,H,r]);rows.append(dict(root=int(r),state=state(r),distance=int(b.D[r]),q=q,one=float(V[1,H,r]),two=float(V[2,H,r]),root_opt=float(V[0,H-1,b.T[r,legal]].max()),root_random=float(V[0,H-1,b.T[r,legal]].mean()),pass64=float(-np.expm1(64*np.log1p(-min(q,1.)))) if q<1 else 1.,pass128=float(-np.expm1(128*np.log1p(-min(q,1.)))) if q<1 else 1.,actions=[dict(a=int(a),p=float(prob[r,a]),q=float(V[0,H-1,b.T[r,a]]),state=state(b.T[r,a])) for a in legal]))
  examples=[];eligible=[r['root'] for r in rows if r['distance']>2 and r['q']<.001 and r['one']>.9]
  for root,budget in [(r,1) for r in sorted(set(([eligible[0]] if eligible else [])+[41245]))]+[(41245,2),(332592,1),(332592,2)]:
   s=root; k=budget;path=[]
   for h in range(H,0,-1):
    if g[s]:break
    legal=np.flatnonzero(b.T[s]>=0); best=legal[np.argmax(V[k-1,h-1,b.T[s,legal]])] if k else -1
    force=bool(k and V[k-1,h-1,b.T[s,best]]>(M.getrow(s)@V[k,h-1,:N])[0]+1e-12)
    a=int(best) if force else int(prob[s].argmax());path.append(dict(state=state(s),remaining=h,distance=int(b.D[s]),q=float(V[0,h,s]),oracle=float(V[k,h,s]),forced=force,action=a,p=float(prob[s,a]),next_q=float(V[0,h-1,b.T[s,a]]),next_oracle=float(V[k-int(force),h-1,b.T[s,a]])))
    if force:k-=1
    s=b.T[s,a]
   examples.append(dict(root=root,budget=budget,history=path,terminal=bool(g[s])))
  out.append(dict(arm=arm,checkpoint_sha=hashlib.sha256(f.read_bytes()).hexdigest(),roots=rows,examples=examples));print(arm,len(roots),len(eligible),'elapsed',time.monotonic()-t,flush=True)
 (P/'results.json').write_text(json.dumps(dict(graph_sha=sha,elapsed=time.monotonic()-t,arms=out),indent=2))
if __name__=='__main__':main()
