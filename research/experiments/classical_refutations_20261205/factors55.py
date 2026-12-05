from itertools import product
import json,sys
from xor_external import measure

data = json.load(open(sys.argv[1]))['factor_coefficients']
def masks(rows):
    return [sum((c%2)<<i for i,c in enumerate(row)) for row in rows]

u,v,w = (masks(data['alpha_U_23x9']),masks(data['beta_V_23x9']),masks(zip(*data['gamma_task_9x23'])))
for a,b in product(range(9),repeat=2):
    out = 0
    for x,y,z in zip(u,v,w):
        if x>>a & y>>b & 1: out ^= z
    assert out==((1<<(3*(a//3)+b%3)) if a%3==b//3 else 0)
for name,rows in zip(('U','V','Wt'),(u,v,w)):
    print(json.dumps(dict(factor=name,**measure(9,rows,3))))
