import json,copy,hashlib
from pathlib import Path
import numpy as np
import run as u
root=Path(__file__).resolve().parent
c=u.load('momentum_corr',root.parent/'noise_retention/corridor.py')
p=root.parent/'noise_aggressive_panel/results/noise_retention/results'
rows=[]
for seed in range(42,46):
 f=p/f'checkpoint-{seed}.json';d=json.loads(f.read_text())
 P,m,v=({k:np.array(z,'f') for k,z in d[a].items()} for a in ('weights','m','v'));W=copy.deepcopy(P);g={k:np.zeros_like(x) for k,x in P.items()}
 long=c.bank(93001,128,2,4,6);same=c.bank(90001,128,2,1,2)
 def ev(w):return {'same6':c.evaluate(w,same,6),'long32':c.evaluate(w,long,32)}
 row={'seed':seed,'source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'base':ev(P),'steps':[]}
 for i in range(1,51):
  c.update(W,m,v,g,600+i,.003)
  if i not in (1,5,20,50):continue
  direct=u.diff(W,P);n=u.norm(direct)
  a={'step':i,'l2':n,'relative':n/u.norm(P),'actual':ev(W),'opposite':ev(u.moved(P,direct,-n)),'random':[]}
  for j in range(16):a['random'].append(ev(u.moved(P,u.direction(P,812100+j),n)))
  row['steps'].append(a)
 rows.append(row)
(root/'momentum_direction.json').write_text(json.dumps(rows,indent=2)+'\n')
