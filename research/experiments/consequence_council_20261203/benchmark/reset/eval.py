import os
from pathlib import Path
import numpy as np,json,time,collections
from train import logits,prob,MODES
P=Path(__file__).resolve().parent
D=np.load(P/'train.npz');E=np.load(P/'eval.npz');T=D['T'];X=D['states'];N=len(X);goal=int(D['goal'])
dist=np.full(N,100,np.int32);dist[goal]=0;front=[goal]
for s in front:
 for z in T[s]:
  if dist[z]==100:dist[z]=dist[s]+1;front.append(z)
assert len(front)==N and np.array_equal(dist,E['distance'])
train=D['train'];test=E['test'];gold=np.array(json.load(open(P/'inputs.json'))['gold'])
def metrics(w,temperature=1):
 p=prob(logits(w,X),temperature);q=np.zeros(N);q[goal]=1
 for d in range(1,int(dist.max())+1):
  roots=np.flatnonzero(dist==d);z=T[roots];q[roots]=(p[roots]*q[z]*(dist[z]==d-1)).sum(1)
 out={}
 for k,rr in [('train',train),('test',test),('gold',gold),('all',np.arange(N))]:
  cur=rr.copy();sz=len(rr);solved=cur==goal;exact=solved.copy();length=np.zeros(sz,np.int32)
  for tick in range(1,10):
   act=p[cur].argmax(1);cur=T[cur,act];first=(cur==goal)&~solved;length[first]=tick;solved|=cur==goal
  exact=solved&(length==dist[rr])
  out[k]=dict(n=sz,mean=float(q[rr].mean()),median=float(np.median(q[rr])),q90=int((q[rr]>=.9).sum()),q50=int((q[rr]>=.5).sum()),q01=int((q[rr]>=.01).sum()),greedy_exact=int(exact.sum()),greedy_length=length.tolist() if k in ('test','train') else None,probabilities=q[rr].tolist() if k in ('test','train') else None)
 return out
def replay(mode):
 M=P/mode;S=json.load(open(M/'summary.json'));r=np.load(M/'roots.npz');acts=np.load(M/'raw_actions.npy',mmap_mode='r');steps,B,G,H=acts.shape;forbid=np.zeros(N,bool);forbid[D['forbid']]=True;assert steps==len(S['rows'])
 total=valid_total=valid_suc=suc=logical=0
 for i in range(steps):
  roots=r['roots'][i];bd=r['budgets'][i];assert np.array_equal(roots,S['rows'][i]['roots']) and np.array_equal(bd,S['rows'][i]['budget'])
  cur=np.repeat(roots,G);budget=np.repeat(bd,G);ac=np.asarray(acts[i].reshape(-1,H));done=np.zeros(len(cur),bool);valid=np.ones(len(cur),bool);success=np.zeros(len(cur),bool)
  for t in range(H):
   ids=np.flatnonzero((~done)&(t<budget));actual=np.flatnonzero(ac[:,t]>=0);assert np.array_equal(ids,actual);ns=T[cur[ids],ac[ids,t]];cur[ids]=ns;valid[ids]&=~forbid[ns];success[ids]|=ns==goal;done[ids]|=ns==goal;logical+=len(ids)
  sv=success.reshape(B,G);vv=valid.reshape(B,G);a=sv.sum(1);b=(sv&vv).sum(1);c=vv.sum(1);assert np.array_equal(a,S['rows'][i]['success']) and np.array_equal(b,S['rows'][i]['valid_success']) and np.array_equal(c,S['rows'][i]['valid'])
  total+=B*G;valid_total+=int(c.sum());valid_suc+=int(b.sum());suc+=int(a.sum())
 assert logical==S['logical']
 return dict(proposals=total,success=suc,valid=valid_total,valid_success=valid_suc,logical=logical)
if __name__=='__main__':
 out={}
 for mode in MODES:
  M=P/mode;t=time.monotonic();w=dict(np.load(M/'initial.npz'));v=dict(np.load(M/'final.npz'));a=metrics(w);b=metrics(v);c=metrics(w,4) if mode=='T4' else a;ver=replay(mode)
  print(mode,'test start/final',a['test']['mean'],b['test']['mean'],'train final',b['train']['mean'],'exact test/train',b['test']['greedy_exact'],b['train']['greedy_exact'],'success',ver['valid_success'],'wall',round(time.monotonic()-t,2),flush=True)
  out[mode]=dict(initial=a,training_initial=c,final=b,replay=ver)
 (P/'evaluation.json').write_text(json.dumps(out,indent=2))
