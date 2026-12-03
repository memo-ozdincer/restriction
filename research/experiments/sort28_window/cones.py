import json
from pathlib import Path

import numpy as np

net = json.loads(Path('network.json').read_text())
first = net[0]
assert sorted(i for e in first for i in e) == list(range(28))
states = np.array([0],dtype=np.uint32)
for i,j in first:
    states = np.concatenate([states, states | (1 << j), states | (1 << i) | (1 << j)])
rows = []
for k, layer in enumerate(net[1:],2):
    for i,j in layer:
        change = ((states >> i) & ~(states >> j)) & 1
        states ^= (change << i) | (change << j)
    states = np.unique(states)
    if 7 <= k <= 12:
        attained = set(map(int,states))
        deps = [{} for _ in range(28)]
        for x in sorted(attained):
            if x.bit_count() == 28:
                continue
            output = 27-x.bit_count()
            for i in range(28):
                if not x & (1<<i) and x | (1<<i) in attained:
                    deps[output].setdefault(i,x)
        rows.append(dict(prefix=k, states=sorted(attained), dependencies=deps))
        m=max(map(len,deps))
        print(k,len(attained),m,[j for j,d in enumerate(deps) if len(d)==m],flush=True)
Path('cones.json').write_text(json.dumps(rows)+'\n')
