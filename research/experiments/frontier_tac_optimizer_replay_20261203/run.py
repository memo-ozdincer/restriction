"""Authenticated TAC replay and fixed step-13 counterfactuals."""
from pathlib import Path
import argparse,hashlib,json,time
import numpy as np
a=argparse.ArgumentParser();a.add_argument('--prior',type=Path,required=True);a.add_argument('--out',type=Path,required=True);p=a.parse_args();prior=p.prior.resolve();out=p.out;out.mkdir(exist_ok=False)
import sys
sys.path.insert(0,str(prior/'source'))
import base_train as bt
import evaluate as ev
bt.LR=4e-5*3
data=np.load(prior/'source/train.npz');X=data['states'];bank=np.load(prior/'results/bank.npz')
kr=bank['kl_rows'];rr=bank['replay_rows'];panel=bank['competence_panel'];rare=ev.E['test'];n=len(X)
ref=dict(np.load(prior/'source/failure/initial.npz'))
def cp(x):return {k:v.copy() for k,v in x.items()}
def zeros(x):return {k:np.zeros_like(v) for k,v in x.items()}
def norm(x):return float(np.sqrt(sum(np.sum(v.astype('d')**2) for v in x.values())))
def delta(x,y):return {k:v.astype('d')-y[k] for k,v in x.items()}
def grad(w,i,mode):
 u=bank[f'rows_{i}'];counts=bank[f'counts_{i}'];rows=np.union1d(np.union1d(u,kr),rr)
 pp=bt.prob(bt.logits(w,X[rows])).astype('f');ix=np.searchsorted(rows,u);cc=np.zeros_like(pp)
 cc[ix]={'pos':counts[0],'signed':counts[1],'neg':counts[1]-counts[0]}[mode]
 g=pp*cc.sum(1,keepdims=True)-cc
 return bt.backward(w,X[rows],g)
def exact(w):
 p=bt.prob(bt.logits(w,X));q=np.zeros(n);q[ev.goal]=1
 for d in range(1,int(ev.dist.max())+1):
  r=np.flatnonzero(ev.dist==d);z=ev.T[r];q[r]=(p[r]*q[z]*(ev.dist[z]==d-1)).sum(1)
 cur=np.arange(n);solved=cur==ev.goal;length=np.zeros(n,np.int32)
 for t in range(1,10):
  act=p[cur].argmax(1);cur=ev.T[cur,act];first=(cur==ev.goal)&~solved;length[first]=t;solved|=cur==ev.goal
 greedy=solved&(length==ev.dist)
 return q,greedy,p
# Exact original training diagnostic closure, same evaluation call shapes as source.
closure=set(panel.tolist());front=list(closure)
for z in front:
 for x in ev.T[z]:
  if ev.dist[x]==ev.dist[z]-1 and int(x) not in closure:closure.add(int(x));front.append(int(x))
crows=np.array(sorted(closure));cq=np.zeros(n)
def competence(w):
 p=bt.prob(bt.logits(w,X[crows]));cq.fill(0);cq[ev.goal]=1
 for dd in range(1,int(ev.dist[panel].max())+1):
  z=np.flatnonzero(ev.dist[crows]==dd);r=crows[z];t=ev.T[r];cq[r]=(p[z]*cq[t]*(ev.dist[t]==dd-1)).sum(1)
 return float(cq[panel].mean())
def h(w):
 z=hashlib.sha256()
 for k,x in sorted(w.items()):z.update(k.encode());z.update(x.tobytes())
 return z.hexdigest()
def replay(mode):
 orig=json.loads((prior/f'results/{mode}_3/report.json').read_text());w=cp(ref);m=zeros(w);v=zeros(w);err=dict(competence=0.,gradient_norm=0.,update_norm=0.,fixed_metrics=0.);capt=None
 for i,row in enumerate(orig['history']):
  if i==12:capt=(cp(w),cp(m),cp(v))
  g=grad(w,i,mode);old=cp(w);bt.adam(w,g,m,v,i+1);comp=competence(w)
  err['competence']=max(err['competence'],abs(comp-row['training_competence']))
  err['gradient_norm']=max(err['gradient_norm'],abs(norm(g)-row['gradient_norm']))
  err['update_norm']=max(err['update_norm'],abs(norm(delta(w,old))-row['update_norm']))
  if (i+1)%40==0:
   a=ev.metrics(w);b=orig['metrics'][str(i+1)]
   for k in a:
    for field in ('mean','q01','q90','greedy_exact'):
     err['fixed_metrics']=max(err['fixed_metrics'],abs(a[k][field]-b[k][field]))
 final=dict(np.load(prior/f'results/{mode}_3/final.npz'));match=all(np.array_equal(x,final[k]) for k,x in w.items())
 assert match and max(err.values())<1e-10,(mode,match,err)
 print('authenticated',mode,err,flush=True)
 return capt,dict(mode=mode,final_hash=h(w),expected_final_hash=h(final),max_error=err,pre_hash=h(capt[0]),pre_m_hash=h(capt[1]),pre_v_hash=h(capt[2]))
signed,sproof=replay('signed');positive,pproof=replay('pos');w0,m0,v0=signed
(out/'replay.json').write_text(json.dumps(dict(signed=sproof,positive=pproof,LR=bt.LR,numpy=np.__version__),indent=2))
# Exact same moment-bearing pre-update state, immutable originals.
g={k:grad(w0,12,k) for k in ('pos','neg','signed')};g['zero']=zeros(w0)
decomp=norm({k:g['pos'][k]+g['neg'][k]-g['signed'][k] for k in w0})
q0,e0,p0=exact(w0);oldp=w0
raw={};records=[]
def row(name,t,w,m,v,gn,stepnorm,step):
 q,e,probs=exact(w);lab=f'{name}__{t}';raw[lab+'_q']=q;raw[lab+'_greedy']=e;raw[lab+'_action']=probs[bank['rows_12']].astype('f')
 r=dict(arm=name,t=t,optimizer_step=step,rare_q=float(q[rare].mean()),broad_q=float(q.mean()),training_q=float(q[panel].mean()),training_source_eval=competence(w),rare_greedy=int(e[rare].sum()),broad_greedy=int(e.sum()),training_greedy=int(e[panel].sum()),grad_norm=gn,step_norm=stepnorm,cumulative_norm=norm(delta(w,w0)),moment_norm=norm(m),second_norm=norm(v),hash=h(w))
 for k,ix in [('rare',rare),('training',panel),('all',np.arange(n))]:
  r[k+'_transitions']={'q90_lost':int(((q0[ix]>=.9)&(q[ix]<.9)).sum()),'q90_gain':int(((q0[ix]<.9)&(q[ix]>=.9)).sum()),'greedy_lost':int((e0[ix]&~e[ix]).sum()),'greedy_gain':int((~e0[ix]&e[ix]).sum()),'q_decrease_gt_0.1':int((q0[ix]-q[ix]>.1).sum()),'q_increase_gt_0.1':int((q[ix]-q0[ix]>.1).sum())}
 records.append(r);print(name,t,r['rare_q'],r['broad_q'],r['training_q'],flush=True)
row('frozen',0,w0,m0,v0,0.,0.,12)
signed_d={}
for mode in ('pos','neg','signed','zero','skip','decay'):
 for kind in (('native','zero_m','fresh') if mode in ('pos','neg','signed') else ('native',)):
  name=f'{mode}_{kind}';w=cp(w0);m=cp(m0);v=cp(v0)
  if kind in ('zero_m','fresh') or mode=='decay':m=zeros(m)
  if kind=='fresh':v=zeros(v)
  step=12
  if mode!='skip':
   step+=1;gg=g.get(mode,g['zero']);bt.adam(w,gg,m,v,step);gn=norm(gg)
  else:gn=0.
  row(name,0,w,m,v,gn,norm(delta(w,w0)),step)
  if name=='signed_native':signed_d[0]=delta(w,w0)
  for t in range(1,11):
   old=cp(w);step+=1;bt.adam(w,g['zero'],m,v,step);row(name,t,w,m,v,0.,norm(delta(w,old)),step)
   if name=='signed_native' and t==10:signed_d[t]=delta(w,w0)
for t,d in signed_d.items():
 for family in ('global','tensor','opposite'):
  for j in range(1 if family=='opposite' else 4):
   rng=np.random.default_rng(5613+100*t+j)
   if family=='opposite':z={k:-x for k,x in d.items()}
   else:
    z={k:rng.normal(size=x.shape) for k,x in d.items()}
    if family=='global':
     a=norm(d)/norm(z);z={k:x*a for k,x in z.items()}
    else:z={k:x*(np.linalg.norm(d[k])/max(np.linalg.norm(x),1e-30)) for k,x in z.items()}
   w={k:(w0[k]+z[k]).astype(w0[k].dtype) for k in w0};row(f'control_{family}_{j}',t,w,m0,v0,0.,norm(delta(w,w0)),12)
raw.update(rare_ids=rare,training_ids=panel,bank_rows=bank['rows_12'])
np.savez_compressed(out/'root_trajectories.npz',**raw)
(out/'records.json').write_text(json.dumps(dict(numpy=np.__version__,decomposition_error=decomp,gradient_norms={k:norm(v) for k,v in g.items()},gradient_dot_pos_neg=sum(float(np.sum(g['pos'][k].astype('d')*g['neg'][k].astype('d'))) for k in g['pos']),reference_norm=norm(w0),records=records),indent=2))
print('DONE',len(records),flush=True)
