"""Reproduce the registered equal-mathematical-trajectory subset."""
import json,gzip
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
d=json.load(gzip.open(P/'traces.json.gz','rt'));banks={x['key']:x for x in d['banks']};res=[]
for row in d['rows']:
 k=row['bank'];cut=int(k.split('-')[-1]);t={k:np.array(v) for k,v in banks[k]['truth'].items()};r={k:np.array(v) for k,v in row['pred'].items()};same=(t['causal-pulse']==t['causal-permanent']).all(1)&(t['causal-pulse']==t['causal-static']).all(1);scope=same&(r['native']==t['native']).all(1)&(r['causal-pulse'][:,cut]==t['causal-pulse'][:,cut]);pc=(r['causal-pulse']==t['causal-pulse']).all(1);pe=(r['causal-permanent']==t['causal-pulse']).all(1);sc=(r['causal-static']==t['causal-pulse']).all(1);pfin=r['causal-pulse'][:,-1]==t['causal-pulse'][:,-1];drop=scope&~pfin&pe&sc;rev=scope&pc&~pe&~sc;cases=[]
 for j in np.flatnonzero(drop|rev):
  wrong=np.flatnonzero(r['causal-pulse'][j]!=t['causal-pulse'][j]);cases.append(dict(index=int(j),type='pulse-fail' if drop[j] else 'pulse-only',truth=t['causal-pulse'][j].tolist(),native=r['native'][j].tolist(),pulse=r['causal-pulse'][j].tolist(),permanent=r['causal-permanent'][j].tolist(),static=r['causal-static'][j].tolist(),swap=banks[k]['causal_swap'][j],first_pulse_error=int(wrong[0])+1 if len(wrong) else None))
 res.append(dict(bank=k,file=row['file'],tick=row['tick'],equal_truth=int(same.sum()),scope=int(scope.sum()),pulse_whole=int((scope&pc).sum()),permanent_whole=int((scope&pe).sum()),static_whole=int((scope&sc).sum()),pulse_fail_both_controls_correct=int(drop.sum()),pulse_only_both_controls_wrong=int(rev.sum()),cases=cases))
(P/'equal_oracle.json').write_text(json.dumps(res,indent=2))
