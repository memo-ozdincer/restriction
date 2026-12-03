import os
from pathlib import Path
import numpy as np,json,itertools,time
from base_train import logits,prob
from train import MODES,ACT
P=Path(__file__).resolve().parent;D=np.load(P/'train.npz');E=np.load(P/'eval.npz');T=D['T'];X=D['states'];N=len(X);goal=int(D['goal']);packed=D['packed'];forbid=np.zeros(N,bool);forbid[D['forbid']]=True
dist=np.full(N,100,np.int32);dist[goal]=0;front=[goal]
for s in front:
 for z in T[s]:
  if dist[z]==100:dist[z]=dist[s]+1;front.append(z)
assert len(front)==N and np.array_equal(dist,E['distance'])
def metrics(w,temp=1):
 p=prob(logits(w,X),temp);q=np.zeros(N);q[goal]=1
 for d in range(1,int(dist.max())+1):
  rr=np.flatnonzero(dist==d);z=T[rr];q[rr]=(p[rr]*q[z]*(dist[z]==d-1)).sum(1)
 out={}
 for k,rr in [('hard_train',D['train']),('easy_pool',D['easy']),('test',E['test']),('gold',E['gold']),('all',np.arange(N))]:
  cur=rr.copy();solved=cur==goal;length=np.zeros(len(rr),np.int32)
  for tick in range(1,10):
   act=p[cur].argmax(1);cur=T[cur,act];first=(cur==goal)&~solved;length[first]=tick;solved|=cur==goal
  exact=solved&(length==dist[rr])
  out[k]=dict(n=len(rr),mean=float(q[rr].mean()),q01=int((q[rr]>=.01).sum()),q90=int((q[rr]>=.9).sum()),greedy_exact=int(exact.sum()),per_root_q=q[rr].tolist() if k in ('test','hard_train','gold') else None)
 return out
def replay(mode):
 S=json.load(open(P/mode/'summary.json'));d=np.load(P/mode/'raw.npz');ac=d['actions'];steps,B,G,H=ac.shape
 hard=easy=vh=ve=mixedh=mixede=logical=0;repeat=0
 for i in range(steps):
  roots=d['roots'][i];budget=d['budgets'][i];assert np.array_equal(roots,S['rows'][i]['roots']) and np.array_equal(budget,S['rows'][i]['budget'])
  cur=np.repeat(roots,G);limits=np.repeat(budget,G);done=np.zeros(len(cur),bool);valid=np.ones(len(cur),bool);success=np.zeros(len(cur),bool);a=ac[i].reshape(-1,H)
  for t in range(H):
   idx=np.flatnonzero(~done&(t<limits));assert np.array_equal(idx,np.flatnonzero(a[:,t]>=0));old=cur[idx];aa=a[idx,t];ns=T[old,aa]
   # independent packed legal action replay for every sampled move
   zz=packed[old].astype(np.uint16);want=zz.copy()
   for j,(u,v) in enumerate(ACT):
    sel=aa==j;want[sel]^=((zz[sel]>>(4*u))&15)<<(4*v)
   assert np.array_equal(want,packed[ns]);valid[idx]&=~forbid[ns];success[idx]|=ns==goal;done[idx]|=ns==goal;cur[idx]=ns;logical+=len(idx)
  ss=success.reshape(B,G);vv=valid.reshape(B,G);assert np.array_equal(ss,d['success'][i]) and np.array_equal(vv,d['valid'][i]);hits=(ss&vv).sum(1);nr=vv.sum(1);mixed=(hits>0)&(hits<nr);assert np.array_equal(hits,S['rows'][i]['valid_success']) and np.array_equal(nr,S['rows'][i]['valid']) and np.array_equal(mixed,S['rows'][i]['mixed'])
  if mode=='failure':
   for j in range(B):
    paths=[bytes(x) for x,good,valid in zip(ac[i,j],ss[j],vv[j]) if valid and not good]
    assert len(paths)==len(set(paths))==S['rows'][i]['excluded'][j]
  hard+=int(hits[:8].sum());easy+=int(hits[8:].sum());vh+=int(nr[:8].sum());ve+=int(nr[8:].sum());mixedh+=int(mixed[:8].sum());mixede+=int(mixed[8:].sum())
 assert logical==S['logical'];return dict(proposals=steps*B*G,hard_success=hard,easy_success=easy,hard_valid=vh,easy_valid=ve,hard_mixed=mixedh,easy_mixed=mixede,logical=logical)
if __name__=='__main__':
 out={};initial=dict(np.load(P/'T1/initial.npz'));out['initial']={str(t):metrics(initial,t) for t in (1,4,8)}
 for mode in MODES:
  t=time.monotonic();w=dict(np.load(P/mode/'final.npz'));a=metrics(w);ver=replay(mode);out[mode]=dict(final=a,replay=ver)
  print(mode,'test',a['test']['mean'],'greedy',a['test']['greedy_exact'],'all',a['all']['mean'],'gold',a['gold']['mean'],'hard rewards',ver['hard_success'],'wall',time.monotonic()-t,flush=True)
 (P/'evaluation.json').write_text(json.dumps(out,indent=2))
