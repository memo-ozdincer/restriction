import json, pathlib,sys,statistics as s
import numpy as np
import run
root=pathlib.Path(sys.argv[1]);rows=[json.loads(f.read_text()) for f in root.glob('*.json') if f.name!='summary.json'];assert len(rows)==16
for seed in (42,43,44,45):
 d=[r for r in rows if r['seed']==seed];assert len(d)==4;assert len(set(r['fork_hash'] for r in d))==1;assert len(set(r['initial_hash'] for r in d))==1
 for k in ('attempts','forward_node_ticks','backward_node_ticks'):assert len(set(r['counts'][k] for r in d))==1
for r in rows:
 w={k:np.array(v,'f') for k,v in r['weights'].items()};n=r['config']['eval_n']
 for kind,depth in [('full',3),('full',6),('full',8),('skew',32)]:
  t=max(6,2*depth+2);k=f'{kind}-{depth}';a=run.evaluate(w,depth,kind,[t],n,90000+depth+1000*int(kind=='skew'))[str(t)];b=r['eval'][k][str(t)];assert a['sampled']==b['sampled'] and a['greedy']==b['greedy'] and abs(a['exact']-b['exact'])<1e-6
summary={}
for mode in run.MODES:
 d=[r for r in rows if r['mode']==mode];summary[mode]={k:{t:s.mean(r['eval'][k][t]['exact'] for r in d) for t in d[0]['eval'][k]} for k in d[0]['eval']};print(mode,{k:{t:round(v,4) for t,v in summary[mode][k].items()} for k in ('full-3','full-6','full-8','skew-32')})
(root/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print('verified paired hashes, compute, and 64 frozen panels')
