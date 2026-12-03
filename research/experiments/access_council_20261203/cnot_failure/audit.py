"""Independent packed legal replay and full path-space mass enumeration on fixed witnesses."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1'
import numpy as np,json,itertools,statistics,collections,math
from pathlib import Path
P=Path(__file__).resolve().parent;D=np.load(P/'inputs.npz');T=D['T'];M=D['matrices'];A=list(itertools.permutations(range(4),2));G=len(A);S=json.load(open(P/'summary.json'))['rows'];GOAL=int(D['goal']);arm_names=list(S[0]['arms'])
packed=np.array([sum(int(m[i,j])<<(4*i+j) for i in range(4) for j in range(4)) for m in M],np.uint16)
L=D['logits'].astype(np.float64);LP=L-np.logaddexp.reduce(L,axis=1)[:,None];P0=np.exp(LP)
rows=[];all_count=0
for r in S:
 x=np.load(P/'runs'/f'{r["i"]:03}.npz');s=int(x['root']);d=int(x['budget']);N=len(x[arm_names[0]+'-actions'])
 assert s==r['root'] and d==r['budget'];row=dict(i=r['i'],root=s,arms={})
 for arm in arm_names:
  a=x[arm+'-actions'];z=np.full(N,s,np.int32);real=np.full(N,packed[s],np.uint16);lp=np.zeros(N)
  for t in range(d):
   ac=a[:,t];lp+=LP[z,ac]
   for j,(u,v) in enumerate(A):
    ii=ac==j;real[ii]^=((real[ii]>>(4*u))&15)<<(4*v)
   z=T[z,ac]
  assert np.array_equal(z,x[arm+'-terminal']) and np.array_equal(real,packed[z]) and np.allclose(lp,x[arm+'-native_logp'],atol=1e-10)
  ok=z==GOAL;assert int(ok.sum())==r['arms'][arm]['success']
  paths=[bytes(v) for v,g in zip(a,ok) if not g];ends=z[~ok]
  assert len(paths)-len(set(paths))==r['arms'][arm]['repeat_failed_paths'];assert len(ends)-len(set(ends))==r['arms'][arm]['repeat_failed_endpoints']
  if arm in ('failure-path','all-path'):assert len(paths)==len(set(paths))
  if arm=='failure-endpoint':assert len(ends)==len(set(ends))
  if arm=='all-path':assert len(set(bytes(v) for v in a))==len(a)
  if arm in ('failure-path','failure-endpoint'):
   q=np.exp(float(x['target_logq'])-x[arm+'-log_remaining']);assert q.max()<=1+1e-8
   row['arms'][arm]=dict(q_cond_before_16=float(q[15]),q_cond_before_64=float(q[63]),q_cond_before_256=float(q[255]),q_cond_before_1024=float(q[-1]),q_cond_first=float(q[r['arms'][arm]['first']-1]),mixed_groups={str(k):int(sum(v.any() and not v.all() for v in np.array_split(ok,len(ok)//k))) for k in (8,16,64,128)})
  all_count+=N
 rows.append(row)
# Witnesses fixed from frozen outcome: first bank root, smallest q among all native-failed, largest failure-path first rank.
native_failed=[r for r in S if all(r['arms'][a]['first'] is None for a in ('T1','T2','T4','T8'))]
pick=sorted(set([0,min(native_failed,key=lambda r:r['q_log'])['i'],max(S,key=lambda r:r['arms']['failure-path']['first'])['i']]))
cert=[]
for i in pick:
 r=S[i];x=np.load(P/'runs'/f'{i:03}.npz');s=r['root'];d=r['budget'];states=np.array([s],np.int32);logmass=np.zeros(1)
 for _ in range(d):logmass=(logmass[:,None]+LP[states]).reshape(-1);states=T[states].reshape(-1)
 assert len(states)==G**d
 q=np.logaddexp.reduce(logmass[states==GOAL]);assert abs(float(q)-r['q_log'])<1e-9
 endpoint=np.full(len(M),-np.inf);np.logaddexp.at(endpoint,states,logmass)
 mask=np.isfinite(endpoint);assert np.array_equal(mask,np.isfinite(x['endpoint_logdist']));assert np.max(np.abs(endpoint[mask]-x['endpoint_logdist'][mask]))<1e-9
 rank=lambda a:int(np.sum(logmass>a+1e-10))+1
 best=float(logmass[states==GOAL].max());record=dict(i=i,root=s,budget=d,total_paths=len(states),native_logq=float(q),goal_endpoint_rank=r['target_endpoint_rank'],best_valid_path_mass_rank=rank(best),best_valid_path_logp=best,checks={})
 pow12=G**np.arange(d-1,-1,-1)
 for arm in ('failure-path','all-path'):
  a=x[arm+'-actions'];z=x[arm+'-terminal'];ids=a@pow12;rem=x[arm+'-log_remaining'];excluded=np.zeros(len(states),bool);checkset=set([0,7,15,31,63,127,255,511,1023,r['arms'][arm]['first']-1]);check=[]
  for j,y in enumerate(ids):
   if j in checkset:
    want=float(np.logaddexp.reduce(logmass[~excluded]));assert abs(want-rem[j])<1e-9,(i,arm,j,want,rem[j]);check.append(dict(proposal=j+1,logremaining=want))
   if z[j]!=GOAL or arm=='all-path':assert not excluded[y];excluded[y]=True
  first=r['arms'][arm]['first']-1;lp=float(logmass[ids[first]]);record['checks'][arm]=dict(first=first+1,first_path_mass_rank=rank(lp),first_path_logp=lp,first_actions=a[first].tolist(),first_logremaining=float(rem[first]),remaining_checks=check)
 # endpoint positive tree mass independently recomputed from complete distribution
 a=x['failure-endpoint-actions'];z=x['failure-endpoint-terminal'];excluded=np.zeros(len(M),bool);rem=x['failure-endpoint-log_remaining'];check=[];checkset=set([0,7,15,31,63,127,255,511,1023,r['arms']['failure-endpoint']['first']-1])
 for j,e in enumerate(z):
  if j in checkset:
   want=float(np.logaddexp.reduce(endpoint[~excluded]));assert abs(want-rem[j])<1e-9;check.append(dict(proposal=j+1,logremaining=want))
  if e!=GOAL:assert not excluded[e];excluded[e]=True
 first=r['arms']['failure-endpoint']['first']-1;lp=float(x['failure-endpoint-native_logp'][first]);record['checks']['failure-endpoint']=dict(first=first+1,first_path_mass_rank=rank(lp),first_path_logp=lp,first_actions=a[first].tolist(),first_logremaining=float(rem[first]),remaining_checks=check)
 cert.append(record)
out=dict(all_proposals_independently_replayed=all_count,rows=rows,exact_witness_path_enumeration=cert,summary={k:{t:float(statistics.median(r['arms'][k][t] for r in rows)) for t in ('q_cond_before_16','q_cond_before_64','q_cond_before_256','q_cond_before_1024','q_cond_first')} for k in ('failure-path','failure-endpoint')})
(P/'audit.json').write_text(json.dumps(out,indent=2));print(out['summary']);print([(r['root'],r['native_logq'],r['goal_endpoint_rank'],r['best_valid_path_mass_rank'],[(k,v['first'],v['first_path_mass_rank']) for k,v in r['checks'].items()]) for r in cert])
