"""Independent NumPy replay of actual test trajectory records."""
from pathlib import Path
import sys,gzip,json,time
import numpy as np
P=Path(__file__).resolve().parent; SRC=P.parent.parent/'latent_block_schedule_20261202';sys.path.insert(0,str(SRC));import base_audit as a
C=16;BANKS=['long-8-1-4-wait','long-8-1-8-wait','long-8-1-16-wait','long-8-3-8-wait','long-16-1-8-wait','long-8-1-8-cycle','static-16-15-long','static-8-4-random']
def replay(w,r,key):
 y=np.array(r['truth']);N,T=y.shape;n=len(r['rowkeys'][0]);x=np.zeros((N,n+1,2*C+1),np.float32);x[np.arange(N),0,r['xkeys']]=1;x[:,0,-1]=1;x[np.arange(N)[:,None],np.arange(1,n+1),r['rowkeys']]=1;z=x.copy();x[np.arange(N)[:,None],np.arange(1,n+1),C+np.array(r['rowvals'])]=1;z[np.arange(N)[:,None],np.arange(1,n+1),C+np.array(r['editvals'])]=1
 cut,L=(0,0) if key.startswith('static') else tuple(map(int,key.split('-')[2:4]));q=a.linear(w,x[:,:1],'enc');rr=a.linear(w,x[:,1:],'enc');ss=a.linear(w,z[:,1:],'enc');pred=[];oracle=[];cur=np.array(r['xkeys'])
 for t in range(T):
  rows=ss if cut<=t<cut+L else rr;table=z if cut<=t<cut+L else x;f=np.full((N,C),-1,int);f[np.arange(N)[:,None],table[:,1:,:C].argmax(-1)]=table[:,1:,C:2*C].argmax(-1);cur=f[np.arange(N),cur];oracle.append(cur.copy());q=a.block(w,q,np.concatenate((q,rows),1));pred.append(a.linear(w,a.norm(w,q[:,0],'final'),'out').argmax(-1))
 assert np.array_equal(np.stack(oracle,1),y);pp=np.stack(pred,1);ref=np.array(r['pred']);return dict(pred_mismatches=int((pp!=ref).sum()),terminal_mismatches=int((pp[:,-1]!=ref[:,-1]).sum()),case_indices=np.flatnonzero((pp!=ref).any(1)).tolist())
def main():
 out=[];t0=time.time()
 for seed in (42,43,44):
  for mode in ('initial','ordinary','irrelevant','wait'):
   p=P/'out'/f'{seed}-{mode}';raw=json.load(gzip.open(str(p)+'-raw.json.gz','rt'));raw=raw if mode=='initial' else raw['eval'];w=a.load_pt(SRC/'inputs'/f'prefix-static-{seed}-ce.pt')['model'] if mode=='initial' else a.load_pt(p.with_suffix('.pt'));out.append(dict(seed=seed,mode=mode,banks={k:replay(w,raw[k],k) for k in BANKS}))
 (P/'audit.json').write_text(json.dumps(dict(seconds=time.time()-t0,rows=out),indent=2));print(sum(q['pred_mismatches'] for r in out for q in r['banks'].values()))
if __name__=='__main__':main()
