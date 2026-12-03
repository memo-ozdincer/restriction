from pathlib import Path
import numpy as np,json
D=Path(__file__).parent;x=np.load(D/'gpu_1479514/random_eval.npz');r={}
names=['left','balanced','right','random91822','random91823']
for k in ('16-16','16-32','64-16','64-32'):
 y=x[k+'_y'];yy=x[k+'_yy'];ok=np.stack([((x[k+'_'+n+'_pred']==y).all(1)&(x[k+'_'+n+'_changed']==yy).all(1)) for n in names])
 s={n:int(a.sum()) for n,a in zip(names,ok)};exclusive={n:int((a&(ok.sum(0)==1)).sum()) for n,a in zip(names,ok)}
 union=int(ok.any(0).sum());best=max(s['left'],s['balanced']);gain=union-best
 p01=int(ok[[0,1]].any(0).sum());p3=int(ok[[0,1,3]].any(0).sum());p03=int(ok[[0,3,4]].any(0).sum())
 r[k]=dict(single=s,exclusive=exclusive,union=union,gain_over_best_left_balanced=gain,left_balanced=p01,left_balanced_random=p3,left_two_random=p03,gate=gain>=10)
 print(k,r[k])
(D/'portfolio_overlap.json').write_text(json.dumps(r,indent=2)+'\n')
