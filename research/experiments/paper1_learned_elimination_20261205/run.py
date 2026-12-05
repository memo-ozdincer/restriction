import sys,os,time,json,gzip,random,importlib.util
from pathlib import Path
import numpy as np
from qiskit.synthesis import synth_cnot_count_full_pmh
P=Path(__file__).resolve().parent;E=P.parent
def mod(name,path):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
# Source snapshots for exact same generation and finisher
scale=mod('scale_archive',E/'paper1_shared_evidence_scale_20261205/scale.py')
friendly=mod('friendly_archive',E/'paper1_solver_friendly_constructions_20261205/run.py')
from run import orient,verify
Finish=friendly.Finish
# Avoid altering old compiler executable: same class, but its path is old experiment. Use its same already-staged executable in new dir.
friendly.P=P
def pivot(m,w,rng):
 r=m.copy();n=len(r);active=list(range(n));l=[];rr=[]
 while len(active)>8:
  k=len(active);rw=r.sum(1,dtype=int);cw=r.sum(0,dtype=int);raw=rw+cw-2
  for j in np.flatnonzero(np.diag(r)==0):
   z=int(np.flatnonzero(r[:,j])[0]);raw[j]=int((r[z]^r[j]).sum())+int(cw[j])
  # Cheap role/structure features: predicted raw cost plus row/column balance, degree asymmetry,
  # local density of pivot interaction, diagonal repair, normalized positional role.
  den=max(k,1)
  feats=np.stack([raw/den,rw/den,cw/den,abs(rw-cw)/den,(r.diagonal()==0).astype(float),(rw*cw)/(den*den),np.arange(k)/den,np.abs(rw-cw)/(rw+cw+1)],1)
  j=int(np.argmin(feats@w))
  if not r[j,j]:
   q=int(np.flatnonzero(r[:,j])[0]);l.append((active[q],active[j]));r[j]^=r[q]
  for i in np.flatnonzero(r[:,j]):
   if i!=j:l.append((active[j],active[i]));r[i]^=r[j]
  for i in np.flatnonzero(r[j]):
   if i!=j:rr.append((active[i],active[j]));r[:,i]^=r[:,j]
  active.pop(j);r=np.delete(np.delete(r,j,0),j,1)
 s=scale.eliminate(r);return l+[(active[a//8],active[a%8]) for a in s]+rr[::-1]
def unframe(s,k,p,n):
 q=np.argsort(p);g=[(int(q[a]),int(q[b])) for a,b in s]
 if k in (1,2):g.reverse()
 if k in (2,3):g=[(b,a) for a,b in g]
 return [a*n+b for a,b in g]
def pmh(m):
 c=synth_cnot_count_full_pmh(m.astype(bool))
 return [(c.find_bit(z.qubits[0]).index,c.find_bit(z.qubits[1]).index) for z in reversed(c.data)]
def run(x,w,co,frame=None,method='pivot'):
 n=len(x);k,p=frame or (0,list(range(n)));t=time.perf_counter();m=orient(x,k,p)
 s=pivot(m,w,None) if method=='pivot' else pmh(m)
 raw=unframe(s,k,p,n);verify(x,raw);o=co.compile(raw,n);verify(x,o)
 return dict(raw=len(raw),score=len(o),seq=o,seconds=time.perf_counter()-t)
def main():
 co=Finish();rng=np.random.default_rng(40111);kinds=['local','block','shallow','dense']
 train=[scale.gen(n,kind,4000+i)[0] for n in (16,32) for kind in kinds for i in range(2)]
 base=np.array([1,0,0,0,0,0,0,0.]);pop=[base]+[base+rng.normal(0,.7,8) for _ in range(7)];hist=[];tt=time.perf_counter()
 for gen in range(4):
  scores=[]
  for i,w in enumerate(pop):
   rr=[run(x,w,co) for x in train];score=sum(z['score'] for z in rr);scores.append(score);hist.append(dict(gen=gen,index=i,w=w.tolist(),score=score,raw=sum(z['raw'] for z in rr),per_root=[z['score'] for z in rr]))
  order=np.argsort(scores);elite=[pop[i] for i in order[:2]];print('train',gen,scores,flush=True);pop=elite+[elite[i%2]+rng.normal(0,.5/(gen+1)**.5,8) for i in range(6)]
 # diverse eight best distinct coefficients ever, no evaluation selection
 learned=[];seen=set()
 for q in sorted(hist,key=lambda r:r['score']):
  z=tuple(q['w'])
  if z not in seen:seen.add(z);learned.append(np.array(z))
  if len(learned)==8:break
 randomw=[base+rng.normal(0,.7,8) for _ in range(8)];train_seconds=time.perf_counter()-tt;rows=[]
 for n in (16,32,64,128):
  for kind in kinds:
   for seed in (50000,50001):
    x,gates=scale.gen(n,kind,seed);f_rng=np.random.default_rng(seed+7000+n);frames=[(0,list(range(n)))]+[(int(f_rng.integers(4)),f_rng.permutation(n).tolist()) for _ in range(7)]
    arms={}
    for method in ('greedy','random','learned','pmh'):
     ws=[base]*8 if method in ('greedy','pmh') else randomw if method=='random' else learned
     rr=[run(x,w,co,fp,'pmh' if method=='pmh' else 'pivot') for w,fp in zip(ws,frames)]
     arms[method]=dict(best=min(z['score'] for z in rr),seconds=sum(z['seconds'] for z in rr),rows=rr)
    rows.append(dict(n=n,kind=kind,seed=seed,known_generator=len(gates),x=x.tolist(),arms=arms))
    print(n,kind,seed,{k:v['best'] for k,v in arms.items()},flush=True)
    with gzip.open(P/'results.json.gz','wt') as f:json.dump(dict(train=hist,train_seconds=train_seconds,learned=[w.tolist() for w in learned],random=[w.tolist() for w in randomw],rows=rows),f,separators=(',',':'))
 co.p.stdin.close();assert co.p.wait()==0
if __name__=='__main__':main()
