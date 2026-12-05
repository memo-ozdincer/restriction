from time import monotonic
from subprocess import run
from pathlib import Path
import json,sys
from nonlinear import span,extend

r=json.loads(Path(sys.argv[2] if len(sys.argv)>2 else 'gold-orbit.json').read_text())
affine=r['affine_inputs']
for budget in (6,7,8):
    start=monotonic()
    args=[budget-6,affine[1],affine[2],*affine,*r['targets']]
    result=run([sys.argv[1]],input=' '.join(map(str,args)),capture_output=True,text=True,check=True).stdout.split()
    if result[0]=='SAT':
        space=span(affine)
        for token in result[2:]:
            a,b=map(int,token.split(','))
            assert a in space and b in space
            space=extend(space,a&b)
        assert len(result[2:])<=budget and set(r['targets'])<=space
    print(json.dumps(dict(budget=budget,status=result[0],nodes=int(result[1]),seconds=monotonic()-start,witness=result[2:])),flush=True)
    if result[0]!='UNSAT':break
