import itertools, json, hashlib
from pathlib import Path
import numpy as np
import run as u
root=Path(__file__).resolve().parent
u.add=u.load('transport_add',root.parent/'noise_addition_selected/base.py')
u.add_banks={w:u.add.tasks(np.random.default_rng(79211+w),128,w,'random') for w in (5,32)}
for x,y in u.add_banks.values():assert all(u.add.verify(a,b) for a,b in zip(x,y))
p=root.parent/'noise_addition_selected/results'
W={(m,i):u.read(p/f'{m}-{i}.json') for m in ('fixed','noise30','logit') for i in range(3)}
rows=[]
pairs=[(('noise30',i),(m,i)) for i in range(3) for m in ('fixed','logit')]+[(('noise30',i),('noise30',j)) for i,j in itertools.combinations(range(3),2)]
for x,y in pairs:
 a,b=W[x],W[y]
 row={'left':x,'right':y,'distance':u.norm(u.diff(a,b)),'left_norm':u.norm(a),'right_norm':u.norm(b),'per_block_distance':{k:float(np.linalg.norm(a[k]-b[k])) for k in a},'interpolation':[],'swaps':[]}
 for f in np.linspace(0,1,11):
  w={k:((1-f)*a[k]+f*b[k]).astype('f') for k in a};row['interpolation'].append({'alpha':float(f),'eval':u.eval_add(w)})
 for recipient,donor,tag in ((a,b,'left'),(b,a,'right')):
  for name,keys in [('backbone',('self','near','obs','bias')),('readout',('sum','sum_b','carry','carry_b'))]+[(k,(k,)) for k in a]:
   w={k:donor[k] if k in keys else recipient[k] for k in a};row['swaps'].append({'recipient':tag,'block':name,'eval':u.eval_add(w)})
 rows.append(row)
(root/'transport.json').write_text(json.dumps(rows,indent=2)+'\n')
