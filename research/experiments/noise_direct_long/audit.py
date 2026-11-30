"""Check fixed budget, exact fork, final independent verification."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import run,base
def main(a):
 p=Path(a.path);screen=json.loads((p/'screen.json').read_text())
 files=sorted(p.glob('*.json'));files=[f for f in files if f.name not in ('screen.json','summary.json')]
 expected=list(run.MODES[:-1])+(['direct256x10'] if screen['run256'] else [])
 assert len(files)==3*len(expected)
 w,m,v,meta=run.load();h=base.hash_state(w,m,v);rows={}
 for f in files:
  z=json.loads(f.read_text());cfg=z['config'];mode=cfg['mode'];j=cfg['stream'];assert z['initial_hash']==h
  plan=run.schedule(mode,z['budget']);assert z['plan']==plan
  ct=z['counts'];ft=sum(24*16*(width+1)*2*width for width in plan)
  assert ct['attempts']==24*16*len(plan) and ct['forward_node_ticks']==ct['backward_node_ticks']==ft
  assert 0<=ct['nonzero']<=len(plan) and 0<=ct['mixed']<=24*len(plan)
  assert ct['forward_node_ticks']+ct['backward_node_ticks']<=z['budget']
  ww={k:np.array(v,'f') for k,v in z['weights'].items()}
  r=run.evalit(ww,32,[64],cfg['eval_n'],97032)['64'];s=z['eval']['32']['64']
  assert r['sampled']==s['sampled'] and r['greedy']==s['greedy'] and abs(r['exact']-s['exact'])<1e-6
  rows[mode,j]=z
 out={}
 for mode in expected:
  out[mode]=[{'stream':j,'updates':len(rows[mode,j]['plan']),'counts':rows[mode,j]['counts'],'eval':rows[mode,j]['eval'],'seconds':rows[mode,j]['seconds']} for j in range(3)]
  print(mode,'32-bit',[round(z['eval']['32']['64']['exact'],6) for z in out[mode]],'256-bit',[round(z['eval']['256']['512']['exact'],6) for z in out[mode]],'mixed',[z['counts']['mixed'] for z in out[mode]])
 (p/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('path');main(p.parse_args())
