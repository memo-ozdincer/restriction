import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1'
import numpy as np,json,math,gzip,itertools
from pathlib import Path
from base_train import logits,prob
from evaluate import D,E,T,X,dist,goal
P=Path(__file__).resolve().parent;MODES=('T1','T4','T8','failure');NS=(1,4,8,16,32,64,128,256,1024);TS=(1,2,4,8)
def dp(p):
 q=np.zeros(len(X));q[goal]=1
 for d in range(1,int(dist.max())+1):
  rr=np.flatnonzero(dist==d);z=T[rr];q[rr]=(p[rr]*q[z]*(dist[z]==d-1)).sum(1)
 assert q.min()>=0 and q.max()<1+1e-12
 return np.clip(q,0,1)
def sm(q):
 return dict(mean=float(q.mean()),q001=int((q>=.001).sum()),q01=int((q>=.01).sum()),q1=int((q>=.1).sum()),q50=int((q>=.5).sum()),q90=int((q>=.9).sum()),passN={str(n):float((1-(1-q)**n).mean()) for n in NS})
Q={};R={};P0={}
for mode in MODES:
 w=dict(np.load(P/mode/'final.npz'));z=logits(w,X);Q[mode]={};R[mode]={}
 for t in TS:
  p=prob(z,t);q=dp(p);Q[mode][t]=q;R[mode][str(t)]={k:sm(q[ids]) for k,ids in [('test',E['test']),('gold',E['gold']),('all',np.arange(len(X)))]}
  if t==1:P0[mode]=p
  print(mode,t,'heldout mean',R[mode][str(t)]['test']['mean'],'pass@32',R[mode][str(t)]['test']['passN']['32'],'pass@128',R[mode][str(t)]['test']['passN']['128'])
envelope={mode:{str(n):max((R[mode][str(t)]['test']['passN'][str(n)],t) for t in TS) for n in NS} for mode in MODES}
test=E['test'];overlap={}
for t in TS:
 a=Q['T8'][t][test];b=Q['failure'][t][test]
 for th in (.001,.01,.1,.5,.9):
  x=a>=th;y=b>=th;overlap[f'T{t}/{th}']=dict(both=int((x&y).sum()),T8_only=int((x&~y).sum()),failure_only=int((~x&y).sum()),neither=int((~x&~y).sum()))
examples=[]
for i in test:
 d=int(dist[i]);s=int(i);seq=[];states=[s];prs=[]
 for _ in range(d):
  a=int(P0['failure'][s].argmax());seq.append(a);prs.append({k:float(P0[k][s,a]) for k in MODES});s=int(T[s,a]);states.append(s)
 if s==goal and Q['T8'][1][i]<.01:
  # direct packed all input exact circuit check
  M=X[i].reshape(4,4).astype(np.uint8);bits=((np.arange(16)[:,None]>>np.arange(4))&1).astype(np.uint8);y=(bits@M.T)&1;A=list(itertools.permutations(range(4),2))
  for a in seq:u,v=A[a];y[:,v]^=y[:,u]
  assert np.array_equal(y,bits)
  examples.append(dict(root=int(i),matrix=M.tolist(),d=d,q={k:float(Q[k][1][i]) for k in MODES},best_T8_inference_q=max(float(Q['T8'][t][i]) for t in TS),states=states,actions=seq,probs=prs))
examples.sort(key=lambda z:-z['q']['failure'])
# actual positive-advantage training witness before/after; fixed selection earliest hard success with logp<-30
w=json.load(gzip.open(P/'failure/witness.json.gz'));trainw=[]
for z in w:
 if z['hard'] and z['valid'] and z['success'] and z['advantage']>0:
  h=z['budget'];pr=np.asarray(z['native_or_tempered_prob'][:h],float)
  if not np.all(pr>0):continue
  lp=float(np.log(pr).sum());zz=dict(z);zz['native_logp_before']=lp;zz['native_logp_final']=float(sum(np.log(P0['failure'][s,a]) for s,a in zip(z['states'][:h],z['actions'][:h])))
  if lp<-30:trainw.append(zz)
trainw.sort(key=lambda z:(z['update'],z['group'],z['rollout']))
out=dict(metrics=R,envelope=envelope,overlap=overlap,hard_heldout_per_root={str(i):{k:{str(t):float(Q[k][t][i]) for t in TS} for k in MODES} for i in test},heldout_greedy_witnesses=examples,early_rare_actual_positive_training_witnesses=trainw[:8],rare_training_witness_count=len(trainw))
(P/'posthoc.json').write_text(json.dumps(out,indent=2));print('envelope',envelope,'witnesses',len(examples),'rare train witnesses',len(trainw));print('top heldout',examples[:1]);print('first train',trainw[:1])
