"""Retrospective union audit; no new model inference, no deployable selector."""
import gzip,json
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
frozen=[];actual=[];opposite=[];random=[];rows_out=[]
y=l=None
for k in [0,16,32,48]:
 rows=[json.loads(x) for x in gzip.open(p/f'pre{k}.jsonl.gz','rt')]
 f=next(x for x in rows if x['arm']=='frozen')
 yy=np.array(f['targets']);ll=np.array(f['hops'])>=13
 if y is not None:assert np.array_equal(yy,y) and np.array_equal(ll,l)
 y,l=yy,ll
 def pred(r,any_loop): 
  z=np.asarray(r['preds'])==y[:,None]
  return (z.any(1) if any_loop else z[:,-1])&l
 a=[r for r in rows if r['arm']=='actual'];o=[r for r in rows if r['arm']=='opposite'];c=[r for r in rows if r['arm'].startswith(('global','tensor','preconditioner'))]
 union=lambda rs,al:int(np.logical_or.reduce([pred(r,al) for r in rs]).sum())
 rows_out.append(dict(checkpoint=k,frozen_final=union([f],False),frozen_any=union([f],True),actual_final=union([f]+a,False),opposite_final=union([f]+o,False),both_final=union([f]+a+o,False),random_final=union([f]+c,False),both_any=union([f]+a+o,True),random_any=union([f]+c,True)))
 frozen.append(f);actual.extend(a);opposite.extend(o);random.extend(c)
print(json.dumps(dict(per_checkpoint=rows_out,all_checkpoints={name:dict(models=len(rs),final=union(rs,False),any_loop=union(rs,True)) for name,rs in [('frozen',frozen),('actual',frozen+actual),('opposite',frozen+opposite),('both',frozen+actual+opposite),('random',frozen+random)]}),indent=2))
