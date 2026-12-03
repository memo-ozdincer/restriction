import hashlib
import json
import sys
import time
from pathlib import Path
from certify import compile_table, lower
from meeting import deploy, plan
from run import parse,sabre

here=Path(__file__).parent
root=Path(sys.argv[1])
start=time.perf_counter()
table=compile_table()
setup=time.perf_counter()-start
res={'table_compilation_seconds':setup,'circuits':[]}
for name in ['adder_n10','adder_n28']:
    which='large' if name.endswith('28') else 'small'
    qasm=root/which/name/(name+'.qasm')
    n,pairs=parse(qasm)
    t=time.perf_counter()
    bound=lower(n,pairs,table)
    t_lp=time.perf_counter()-t
    t=time.perf_counter()
    route=plan(n,pairs,4)
    t_meet=time.perf_counter()-t
    ordered=sabre(n,pairs)
    ordinary,t_sabre=deploy(qasm,n)
    res['circuits'].append(dict(name=name,interactions=pairs,sha256=hashlib.sha256(qasm.read_bytes()).hexdigest(),
        bound=bound,seconds_lp=t_lp,route=route,seconds_route=t_meet,ordered_sabre=ordered,sabre=ordinary,seconds_sabre=t_sabre))
    (here/'scale.json').write_text(json.dumps(res,separators=(',',':'))+'\n')
    print(name,bound['bound'],route['cost'],min(ordered),min(ordinary),t_lp,t_meet,flush=True)
