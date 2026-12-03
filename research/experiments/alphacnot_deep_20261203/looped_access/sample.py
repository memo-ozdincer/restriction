"""Actual frozen native rollouts via exact cache of every forward output.
Every lookup is charged its logical recurrent calls."""
from pathlib import Path
import numpy as np, sys,json
P=Path(sys.argv[1]);files=sorted(P.glob('ck*_audit.npz'),key=lambda p:int(p.stem.split('_')[0][2:]));R=32;A=np.asarray([(i,j) for i in range(4) for j in range(4) if i!=j]);I=np.eye(4,dtype=np.uint8);rng=np.random.default_rng(174046)
for f in files:
 z=np.load(f,allow_pickle=False);states=z['states'];d=z['d'];T=z['T'];logits=z['logits'];look={s:i for i,s in enumerate(states)};roots=np.array([look[s] for s in z['holdout']]);out={}
 for mode in ('T1','T2','T4','trajectory_mixed_depth','decision_mixed_depth'):
  s=np.repeat(roots,R);done=d[s]==0;n=len(s);lens=np.zeros(n,int);calls=np.zeros(n,int);seq=np.full((n,12),255,np.uint8);depths=seq.copy();l0=rng.integers(1,8,n) if mode=='trajectory_mixed_depth' else np.full(n,4,int);temp=float(mode[-1]) if mode.startswith('T') else 1.
  for tick in range(12):
   ids=np.flatnonzero(~done);ll=rng.integers(1,8,len(ids)) if mode=='decision_mixed_depth' else l0[ids]
   pp=logits[ll-1,s[ids]].astype('d')/temp;pp=np.exp(pp-pp.max(1,keepdims=True));pp/=pp.sum(1,keepdims=True);aa=(rng.random(len(ids))[:,None]>pp.cumsum(1)).sum(1).clip(0,11)
   seq[ids,tick]=aa;depths[ids,tick]=ll;lens[ids]+=1;calls[ids]+=ll;s[ids]=T[s[ids],aa];done[ids]=d[s[ids]]==0
  # independent matrix replay all successful sampled paths
  success=np.flatnonzero(done);x=((states[np.repeat(roots,R)[success]][:,None]>>np.arange(16))&1).astype(np.uint8).reshape(-1,4,4);x0=np.arange(len(x))
  for tick in range(12):
   ids=np.flatnonzero(seq[success,tick]!=255);co,ta=A[seq[success[ids],tick]].T;x[ids,ta]^=x[ids,co]
  assert np.all(x==I)
  best=np.where(done,lens,99).reshape(len(roots),R).min(1);out[mode]=dict(solved=int(done.sum()),optimal=int((done&(lens==np.repeat(d[roots],R))).sum()),root_solved=int((best<99).sum()),root_optimal=int((best==d[roots]).sum()),logical_calls=int(calls.sum()),proposals=n)
  np.savez_compressed(P/f'{f.stem}_{mode}_sample.npz',roots=np.repeat(states[roots],R),seq=seq,depths=depths,done=done,length=lens,calls=calls)
 print(f.stem,out,flush=True);(P/f'{f.stem}_sample.json').write_text(json.dumps(out,indent=2))
