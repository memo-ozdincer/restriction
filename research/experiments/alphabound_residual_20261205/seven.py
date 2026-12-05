import ast
import hashlib
import json
import random
import time
from collections import Counter
from functools import lru_cache
from pathlib import Path

# Load the frozen theorem functions without running the width-four census at import.
n=7
identity=tuple(1<<i for i in range(n))
source=Path(__file__).resolve().parents[1]/'selection_safe_prune/published.py'
tree=ast.parse(source.read_text())
tree.body=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name!='compare']
exec(compile(tree,str(source),'exec'))

gates=[(a,b) for a in range(n) for b in range(n) if a!=b]
def move(m,g):
    a,b=g
    return m[:b]+(m[b]^m[a],)+m[b+1:]

def ball(root,depth):
    layer=[root]
    dist={root:0}
    for k in range(depth):
        frontier=[]
        for m in layer:
            for g in gates:
                v=move(m,g)
                if v not in dist:
                    dist[v]=k+1
                    frontier.append(v)
        layer=frontier
    return dist

def host_prunes(m,budget):
    changed=[i for i in range(n) if m[i]!=identity[i]]
    if len(changed)+1!=budget:
        return False
    delta=[a^b for a,b in zip(m,identity)]
    endpoints=set(m)|set(identity)
    if all(delta[i] in endpoints for i in changed):
        return False
    for i in changed:
        others=set(m[:i]+m[i+1:]+identity[:i]+identity[i+1:])
        needed={delta[j] for j in changed if j!=i}-endpoints
        for control in others:
            x=identity[i]^control
            if x and x^m[i] in others and needed<={x}:
                return False
    return True

goal=ball(identity,3)
rng=random.Random(70507)
targets=[]
while len(targets)<32:
    path=rng.choices(gates,k=7)
    if len(set(i for g in path for i in g))!=7:continue
    m=identity
    for g in path:m=move(m,g)
    targets.append(m)

def solve(root,extra):
    nodes=0
    @lru_cache(None)
    def baseline(m):
        return max(missing(m),lmc(m,True))
    def feasible(m,k,prev=None):
        nonlocal nodes
        nodes+=1
        if k<=3:return goal.get(m,4)<=k
        if baseline(m)>k:return False
        if extra and (host_prunes(m,k) or host_prunes(transpose(m),k)):return False
        return any(feasible(move(m,g),k-1,g) for g in gates if g!=prev)
    depth=next(k for k in range(8) if feasible(root,k))
    return depth,nodes

if __name__=='__main__':
    rows=[]
    for arm in [False,True,True,False]:
        start=time.monotonic()
        costs=[solve(t,arm) for t in targets]
        rows.append(dict(host=arm,seconds=time.monotonic()-start,nodes=sum(n for _,n in costs),
                         depths=[d for d,_ in costs]))
    # Full radius-three balls prove every distance <=6; creation path gives <=7.
    truth=[]
    for t in targets:
        f=ball(t,3)
        truth.append(min([7]+[f[m]+goal[m] for m in f.keys() & goal.keys()]))
    assert all(r['depths']==truth for r in rows)
    print(json.dumps(dict(seed=70507,targets=targets,truth=truth,arms=rows)))
