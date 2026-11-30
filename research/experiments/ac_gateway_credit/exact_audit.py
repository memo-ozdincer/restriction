import argparse, json, hashlib, time
from pathlib import Path
import run as r
import numpy as np
from scipy.sparse import csr_matrix

p=argparse.ArgumentParser();p.add_argument('--results',type=Path, required=True)
p.add_argument('--arms',nargs='+',default=['ordinary','std','positive','episode'])
args=p.parse_args();P=args.results
r.CAP=11;r.ST,r.T,r.L=r.graph(r.CAP)
bankrec=json.loads((P/'bank.json').read_text())
assert hashlib.sha256(r.T.tobytes()).hexdigest()==bankrec['transition_sha256']
r.BANK,r.D,r.LOW=r.make_bank(r.ST,r.T,r.L,r.CAP)
assert r.BANK==bankrec['tasks']
r.F=r.encode(r.ST);N=len(r.ST)
ix=np.flatnonzero(r.T.ravel()>=0)
row=ix//r.A
col=r.T.ravel()[ix]
goal=r.L==2; low=r.LOW>=0
roots=[t for t in r.BANK if t['split']=='test']
rootids=np.array([t['root'] for t in roots])
out=[];start=time.monotonic()
stored_count=stored_wins=0
for seed in (42,43,44,45):
 d=json.loads((P/f'seed{seed}.json').read_text())
 for arm in args.arms:
  for q in d['arms'][arm]['evaluation']:
   for k in ('win','fail'):
    trace=q.get(k+'_example')
    if trace is None:continue
    end=r.replay(r.ST[q['root']],trace,11)
    assert (r.length(end)==2)==(k=='win')
    if k=='win':assert end[0].lower()!=end[1].lower()
    stored_count+=1;stored_wins+=k=='win'

for seed in (42,43,44,45):
 for arm in args.arms:
    policy=r.Policy(seed)
    with np.load(P/f'seed{seed}-{arm}.npz') as z: policy.w=[z[f'w{i}'] for i in range(4)]
    prob=np.concatenate([policy.probs(np.arange(i,min(i+8192,N))) for i in range(0,N,8192)],axis=0).astype(np.float64)
    prob/=prob.sum(1,keepdims=True)
    pm=csr_matrix((prob.ravel()[ix],(row,col)),shape=(N,N))
    val=goal.astype(float);ent=low.astype(float)
    for n in range(64):
        val=pm@val;val[goal]=1
        ent=pm@ent;ent[low]=1
    assert np.all(ent+1e-13>=val)
    d=dict(seed=seed,arm=arm,rows=[dict(root=t['root'],label=t['label'],pair=t['pair'],win=float(val[t['root']]),entry=float(ent[t['root']]),conditional_win=float(val[t['root']]/max(ent[t['root']],1e-300))) for t in roots])
    out.append(d)
    (P/'exact_audit.json').write_text(json.dumps(dict(results=out,stored_verified=stored_count,stored_wins=stored_wins,seconds=time.monotonic()-start),indent=2))
    s=next(a for a in d['rows'] if a['root']==340520)
    print(seed,arm,s,'elapsed',round(time.monotonic()-start,2),flush=True)
