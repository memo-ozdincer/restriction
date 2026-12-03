import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import numpy as np,itertools,json
from train import logits,prob,MODES
from eval import D,E,T,X,dist,goal,train,test,gold
P=Path(__file__).resolve().parent
NVALUES=(1,4,8,16,32,64,128,256,1024);TEMPS=(1,2,4)
def qdp(p):
 q=np.zeros(len(X));q[goal]=1
 for d in range(1,int(dist.max())+1):
  roots=np.flatnonzero(dist==d);z=T[roots];q[roots]=(p[roots]*q[z]*(dist[z]==d-1)).sum(1)
 assert q.min()>=0 and q.max()<1.000000000001
 return np.clip(q,0,1)
def passes(q,n):
 return 1-((1-q)**n)
def summary(q):
 return dict(mean=float(q.mean()),q01=int((q>=.01).sum()),q50=int((q>=.5).sum()),q90=int((q>=.9).sum()),passN={str(n):float(passes(q,n).mean()) for n in NVALUES},N90={str(n):int((passes(q,n)>=.9).sum()) for n in NVALUES})
def mix(qs,n):
 alloc=[n//len(qs)+(i<n%len(qs)) for i in range(len(qs))]
 return 1-np.prod(np.stack([(1-q)**k for q,k in zip(qs,alloc)]),axis=0)
def inv(m):
 x=m.copy();v=np.eye(4,dtype=np.uint8)
 for c in range(4):
  j=c+np.flatnonzero(x[c:,c])[0];x[[c,j]]=x[[j,c]];v[[c,j]]=v[[j,c]]
  for i in range(4):
   if i!=c and x[i,c]:x[i]^=x[c];v[i]^=v[c]
 return v
def key(m):return sum(int(m[i,j])<<(4*i+j) for i in range(4) for j in range(4))
lookup={int(p):i for i,p in enumerate(D['packed'])}
M=X.reshape(len(X),4,4).astype(np.uint8);perms=list(itertools.permutations(range(4)))
orbits=np.array([[lookup[key(b[np.ix_(p,p)])] for b in (M[i],M[i].T,inv(M[i]),inv(M[i]).T) for p in perms] for i in test])
assert np.array_equal(dist[orbits],np.broadcast_to(dist[test,None],orbits.shape))
qs={};results={};zs={}
for mode in MODES:
 w=dict(np.load(P/mode/'final.npz'));z=logits(w,X);zs[mode]=z
 for t in TEMPS:
  q=qdp(prob(z,t));k=f'{mode}-T{t}';qs[k]=q[test];results[k]=dict(test=summary(q[test]),gold=summary(q[gold]),all=summary(q),raw=q[test].tolist())
  if mode=='ordinary':
   qo=q[orbits].mean(1);ko=f'original-random-frame-T{t}';qs[ko]=qo;results[ko]=dict(test=summary(qo),raw=qo.tolist())
mixtures={}
for mode in MODES:
 keys=[f'{mode}-T{t}' for t in TEMPS];mixtures[mode+'-temp-portfolio']={str(n):float(mix([qs[x] for x in keys],n).mean()) for n in NVALUES}
for reset in ['reset-head','reset-all']:
 keys=['ordinary-T1','T4-T1',reset+'-T1'];mixtures['orig-T4-'+reset]={str(n):float(mix([qs[x] for x in keys],n).mean()) for n in NVALUES}
overlap={}
for reset in ['reset-head','reset-all']:
 for t in TEMPS:
  a=qs[f'T4-T{t}'];b=qs[f'{reset}-T{t}']
  for th in (.01,.5,.9):
   x=a>=th;y=b>=th;overlap[f'{reset}/T{t}/{th}']=dict(both=int((x&y).sum()),T4_only=int((x&~y).sum()),reset_only=int((~x&y).sum()),neither=int((~x&~y).sum()))
# Explicit example of acquired greedy trajectory with old native q very small.
phead=prob(zs['reset-head']);pold=prob(zs['ordinary']);pt4=prob(zs['T4'])
examples=[]
for j,i in enumerate(test):
 s=int(i);path=[];states=[s];ps=[]
 for tick in range(dist[i]):
  a=int(phead[s].argmax());path.append(a);ps.append([float(zz[s,a]) for zz in (pold,pt4,phead)]);s=int(T[s,a]);states.append(s)
 if s==goal and qs['T4-T1'][j]<.01:
  examples.append(dict(root_id=int(i),root=M[i].tolist(),distance=int(dist[i]),q_old=float(qs['ordinary-T1'][j]),q_T4=float(qs['T4-T1'][j]),q_reset_head=float(qs['reset-head-T1'][j]),states=states,actions=path,per_action_probs_old_T4_head=ps))
examples.sort(key=lambda x:-x['q_reset_head'])
out=dict(results=results,mixtures=mixtures,overlap=overlap,test_ids=test.tolist(),orbit_ids=orbits.tolist(),examples=examples)
(P/'coverage.json').write_text(json.dumps(out,indent=2))
for k,v in results.items():print(k, 'q',round(v['test']['mean'],5),'q01',v['test']['q01'],'pass@32',round(v['test']['passN']['32'],4),'pass@128',round(v['test']['passN']['128'],4),'pass@1024',round(v['test']['passN']['1024'],4))
print('mixtures',mixtures,'witnesses',len(examples))
