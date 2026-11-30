"""Inspect the already recorded seed45 prefix-adder failure, not select a new one."""
import importlib.util,json,hashlib
from pathlib import Path
import numpy as np
import trace as audit
ROOT=Path(__file__).resolve().parent
S=ROOT.parent/'noise_frozen_scale/run.py';spec=importlib.util.spec_from_file_location('scale',S);scale=importlib.util.module_from_spec(spec);spec.loader.exec_module(scale)
def main():
 ch,outs,x,y,D,meta=scale.bank('add',1024,'prefix','none',8,67124)
 # Rebuild exactly from leaf inputs and topology, with an oracle independent of the original vectorized checker.
 leaf=ch[:,0]<0;bits=x[:,leaf,1].astype(int);xx=audit.encode(ch,bits);assert np.array_equal(x,xx);truth=audit.independent_oracle(ch,bits);assert np.array_equal(truth[:,outs],y)
 depth=audit.depths(ch);R=[]
 for f in (ROOT.parent/'noise_generalization_panel/results/noise_nand_tree/results/noise30-45.json',ROOT.parent/'noise_capacity_comparison/results/nand-42-noise30-h2-u0.json'):
  r,w=audit.read(f);h=np.zeros((len(x),len(ch),len(w['bias'])),'f');steps=[];t0=2*(D+1);checkpoints={1,2,4,8,16,32,D+1,t0,t0*2,t0*3};previous=None
  for t in range(1,t0*3+1):
   h=np.concatenate([audit.step(w,xx[i:i+2],ch,h[i:i+2]) for i in range(0,len(x),2)]);p=audit.decode(w,h);g=p>.5
   if t in checkpoints:
    bad=np.argwhere(g[:,outs]!=y);gbad=np.argwhere(g!=truth);steps.append(dict(tick=t,whole_correct=int(np.all(g[:,outs]==y,1).sum()),wrong_output_count=len(bad),wrong_all_nodes=len(gbad),wrong_by_depth={str(int(d)):int((depth[gbad[:,1]]==d).sum()) for d in np.unique(depth[gbad[:,1]])},first_wrong_outputs=[dict(sample=int(i),bit=int(b),node=int(outs[b]),true=int(y[i,b]),pred=int(g[i,outs[b]]),p1=float(p[i,outs[b]]),depth=int(depth[outs[b]])) for i,b in bad[:32]]))
  R.append(dict(policy=f.name,bank_sha256=meta['bank_sha256'],ticks=t0,rows=steps))
  print(f.name,[(v['tick'],v['whole_correct'],v['wrong_output_count'],v['wrong_all_nodes']) for v in steps],flush=True)
 (ROOT/'failure.json').write_text(json.dumps(R,indent=2)+'\n')
if __name__=='__main__':main()
