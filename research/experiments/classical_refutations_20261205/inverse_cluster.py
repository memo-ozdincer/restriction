from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run
import json

r = json.loads(Path('orbit-30.json').read_text())
aff = r['affine_inputs']
def check(witness):
    have={0}
    for v in aff: have|={x^v for x in have}
    for token in witness:
        a,b=map(int,token.split(','))
        assert a in have and b in have
        have|={x^(a&b) for x in have}
    assert set(r['targets'])<=have

for budget in (7,8):
    query=' '.join(map(str,[budget-6,aff[1],aff[2],*aff,*r['targets']]))
    def solve(i):
        out=run(['./gold-search',str(i),'192'],input=query,text=True,capture_output=True,check=True).stdout.split()
        if out[0]=='SAT': check(out[4:])
        return dict(budget=budget,shard=i,status=out[0],nodes=int(out[1]),total=int(out[2]),
                    assigned=int(out[3]),witness=out[4:])
    with ThreadPoolExecutor(max_workers=192) as pool:
        results=list(pool.map(solve,range(192)))
    for row in results: print(json.dumps(row),flush=True)
    if all(row['status']=='UNSAT' for row in results):
        assert {row['total'] for row in results}=={sum(row['assigned'] for row in results)}
        if budget==7: assert sum(row['nodes']-1 for row in results)==497
