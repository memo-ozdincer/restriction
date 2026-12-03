from collections import deque
from itertools import permutations
from pathlib import Path
import json
import numpy as np

base=Path(__file__).resolve().parent
z=np.load(base.parent/'alphacnot_deep_20261203/looped_access/artifacts/ck1600_audit.npz')
gates=list(permutations(range(4),2))
def apply(s,pair):
    rows=[s>>(4*i)&15 for i in range(4)]
    i,j=pair
    rows[j]^=rows[i]
    return sum(x<<(4*k) for k,x in enumerate(rows))
identity=sum(1<<(5*k) for k in range(4))
distance={identity:0}
q=deque([identity])
while q:
    s=q.popleft()
    for gate in gates:
        v=apply(s,gate)
        if v not in distance:
            distance[v]=distance[s]+1
            q.append(v)
states=list(distance)
assert len(states)==20160
ix={s:i for i,s in enumerate(states)}
lookup={int(s):i for i,s in enumerate(z['states'])}
transition=np.array([[ix[apply(s,g)] for g in gates] for s in states])
l=z['logits'][3,[lookup[s] for s in states]].astype(float)
p=np.exp(l-l.max(1,keepdims=True))
p/=p.sum(1,keepdims=True)
root=53750
assert root in z['holdout'] and distance[root]==6
first_hits=[]
for gate in [(0,2),(2,0)]:
    s=apply(root,gate); v=np.zeros(len(states));v[ix[s]]=1
    hits=[0.]
    for _ in range(9):
        v=np.bincount(transition.ravel(),weights=(p*v[:,None]).ravel(),minlength=len(v))
        hits.append(float(v[ix[identity]]))
        v[ix[identity]]=0
    assert abs(v.sum()+sum(hits)-1)<1e-11
    first_hits.append(dict(gate=gate,remaining=distance[s],by_six=sum(hits[:6]),by_ten=sum(hits),first_hits=hits))
assert all(row['remaining']==5 for row in first_hits)
assert first_hits[0]['by_six']-first_hits[1]['by_six']>.8
assert first_hits[1]['by_ten']-first_hits[0]['by_ten']>.038
result=dict(root=root,dist=distance[root],records=first_hits)
print(json.dumps(result))
(base/'check.json').write_text(json.dumps(result,indent=1)+'\n')
