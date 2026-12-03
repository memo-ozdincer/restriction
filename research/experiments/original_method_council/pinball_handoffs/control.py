import json,time,sys
from pathlib import Path
import numpy as np
from run import ROOT,RUN,P,Course,HOLD,stream,rollout

def main():
 c=Course();rows=json.loads((P/'results.json').read_text())['rows'];out=[];t=time.time()
 for r in rows:
  seed=r['seed'];e,l=r['pair'];d=json.loads((RUN/f'{seed}-fixed60.json').read_text());weights=np.array([d[str(e)]['weights'],d[str(l)]['weights']]);starts=np.tile(c.start,(128,1));shape=(c.c.horizon//HOLD,128,2);diag,_=rollout(c,weights,starts,stream(seed,102).normal(0,.45,shape));ff=~diag[0]&~diag[1];assert ff.sum()==r['both_failed'];native=[]
  for key in range(2000,2006):
   hit,_=rollout(c,weights,starts,stream(seed,key).normal(0,.45,shape));native.extend(hit)
  native=np.array(native);resc=ff&native.any(axis=0);out.append(dict(seed=seed,pair=[e,l],both_failed=int(ff.sum()),distinct_handoff_rescue=r['distinct_rescued'],distinct_native_resample_rescue=int(resc.sum()),per_native_attempt=native.sum(axis=1).tolist(),rescued_indices=np.flatnonzero(resc).tolist()));print(seed,e,l,r['distinct_rescued'],int(resc.sum()),flush=True)
 (P/'control.json').write_text(json.dumps(dict(wall_seconds=time.time()-t,rows=out),indent=2))
if __name__=='__main__':main()
