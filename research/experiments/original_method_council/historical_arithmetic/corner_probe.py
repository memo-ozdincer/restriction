from pathlib import Path
import json,itertools
import numpy as np
ROOT=Path(__file__).resolve().parent
from audit import cert
p=json.loads((ROOT/'partial_certificate.json').read_text());w={k:np.array(v,'f') for k,v in json.loads(cert.FILE.read_text())['weights'].items()};classes={r['name']:r['box'] for r in p['new_classes']};classes.update({k:cert.floats(v) for k,v in cert.B.items()});F=cert.floats(cert.FULL)
def corners(b):return list(itertools.product(*zip(*b)))
rows=[]
for a,b in itertools.combinations_with_replacement(['P2G11','P2L0','P6G11','P6L0'],2):
 cs=np.array(list(itertools.product(corners(classes[a]),corners(classes[b]),corners(F))),'f');c=cs[:,:2].sum(1);h=cs[:,2].copy();hist=[]
 for k in range(50):
  h=np.tanh(h@w['self']+c@w['left']+w['obs'][2]+w['bias']);z=h@w['out']+w['ob'];hist.append((z[:,1]-z[:,0]).tolist())
 hist=np.array(hist);i=int(hist[-1].argmax());rows.append(dict(children=[a,b],wrong_final=int((hist[-1]>0).sum()),n=len(cs),worst_case=dict(states=cs[i].tolist(),margins=hist[:,i].tolist())))
(ROOT/'corners.json').write_text(json.dumps(rows,indent=2)+'\n')
for r in rows:print(r['children'],r['wrong_final'],r['worst_case']['margins'][-1],r['worst_case']['states'])
