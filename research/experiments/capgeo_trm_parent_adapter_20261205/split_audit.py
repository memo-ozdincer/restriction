import json
from pathlib import Path
p=Path(__file__).parent
def norm(b):
 m={};return tuple(0 if v==0 else m.setdefault(v,len(m)+1) for v in b)
def sigs(name):
 r=json.loads((p/f'{name}_pairs.json').read_text())['rows'];out=set()
 for x in r:
  q=x['original'].copy();q[x['edit_index']]=0
  out.update(norm(z) for z in (q,x['original'],x['edited']))
 return out
sets={k:sigs(k) for k in ('train','validation','test')}
for a,b in [('train','validation'),('train','test'),('validation','test')]:
 print(a,b,len(sets[a]&sets[b]));assert not sets[a]&sets[b]
