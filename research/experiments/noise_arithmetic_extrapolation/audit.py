"""Local frozen replay of critical 256-bit panels and source policy hashes."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import run
root=Path(__file__).resolve().parent
src=root.parent/'noise_aggressive_panel/results/noise_cross_domain/results'
dst=root.parent/'noise_cross_domain_panel/results/noise_arithmetic_extrapolation/results'
errs=[];d=0.;checks=0
for f in sorted(dst.glob('*.json')):
 r=json.loads(f.read_text());sf=src/f.name
 assert hashlib.sha256(sf.read_bytes()).hexdigest()==r['source_sha256']
 if r['mode'] not in ('fixed','noise30'):continue
 w={k:np.array(v,'f') for k,v in json.loads(sf.read_text())['weights'].items()}
 for kind in ('balanced','propagate'):
  seed=1009000+256*10+int(kind=='propagate');x,y=run.bank(256,kind,128,seed)
  a=run.sweep(w,x,y,[512],seed+1)['512'];b=r['eval'][f'256-{kind}']['512'];checks+=1
  d=max(d,abs(a['exact']-b['exact']))
  if a['sampled']!=b['sampled'] or a['greedy']!=b['greedy'] or abs(a['exact']-b['exact'])>1e-6:errs.append((f.name,kind,a,b))
out={'source_hashes_checked':20,'evaluation_panels_checked':checks,'max_probability_difference':d,'discrepancies':errs}
(root/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
