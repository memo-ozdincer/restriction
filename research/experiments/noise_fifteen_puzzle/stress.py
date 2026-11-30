import json,subprocess
from pathlib import Path
import numpy as np
import run
b=json.loads(Path('bank.json').read_text());rng=np.random.default_rng(171911);seen={tuple(q['state']) for q in b['medium']+b['hard']};rows=[]
while len(rows)<512:
 n=int(rng.integers(64,101));s=run.scramble(rng,n);m=run.manhattan(s)
 if s in seen or m<26:continue
 seen.add(s);rows.append(dict(state=s,scramble=n,manhattan=m))
a=''.join(f'{i} '+' '.join(map(str,q['state']))+'\n' for i,q in enumerate(rows))
Path('stress_candidates.txt').write_text(a)
p=subprocess.run(['/tmp/noise-fifteen-solver-20261130'],input=a,text=True,capture_output=True,check=True)
Path('stress_solver_output.txt').write_text(p.stdout)
out=[]
for line in p.stdout.splitlines():
 i,h,solved,n,d,*acts=map(int,line.split());q=rows[i]
 assert h>=q['manhattan']
 if solved:
  assert len(acts)==d;s=tuple(q['state'])
  for a in acts:s=run.base.move_tuple(s,a,4,4)
  assert s==tuple(map(int,run.GOAL))
 elif len(out)<16:out.append(dict(**q,pdb=h,expanded=n))
Path('stress_bank.json').write_text(json.dumps(out,indent=2)+'\n')
print('stress count',len(out), 'PDB lower bounds',[q['pdb'] for q in out])
