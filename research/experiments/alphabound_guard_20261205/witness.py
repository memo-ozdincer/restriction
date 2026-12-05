"""Recover an explicit short word verifying a GL5 transfer failure."""
import ast
import json
from collections import Counter
from pathlib import Path

here=Path(__file__).resolve().parent
n=5
identity=tuple(1<<i for i in range(n))
src=here.parent/'selection_safe_prune/published.py'
tree=ast.parse(src.read_text())
tree.body=[v for v in tree.body if isinstance(v,ast.FunctionDef) and v.name!='compare']
exec(compile(tree,str(src),'exec'))
def host(rows):
    endpoints=set(rows)|set(identity)
    changed=[i for i in range(n) if rows[i]!=identity[i]]
    others=lambda i:set(rows[:i]+rows[i+1:]+identity[:i]+identity[i+1:])
    def missing_on(indices):
        return {rows[j]^identity[j] for j in indices}-endpoints
    if not missing_on(changed):return len(changed)
    for i in changed:
        available=others(i)
        need=missing_on([j for j in changed if j!=i])
        for a in available:
            x=a^identity[i]
            if x and x^rows[i] in available and need<={x}:return len(changed)+1
    return len(changed)+2

def neighbors(rows):
    for i in range(n):
        for j in range(n):
            if i!=j:yield (i,j),rows[:j]+(rows[j]^rows[i],)+rows[j+1:]
def layer(root,depth):
    found={root:()};front=[root]
    for _ in range(depth):
        nxt=[]
        for v in front:
            for gate,w in neighbors(v):
                if w not in found:
                    found[w]=found[v]+(gate,);nxt.append(w)
        front=nxt
    return found
m=json.loads((here/'transfer.json').read_text())['unsafe_matrix']
rows=tuple((m>>(n*i))&31 for i in range(n))
assert all(x.bit_count()>1 for x in rows) and transpose(rows)!=rows and inverse(rows)==rows
base=max(lmc(rows,True),missing(rows),host(rows),host(transpose(rows)))
a,b=layer(identity,base//2),layer(rows,(base+1)//2)
path=min((a[x]+b[x][::-1] for x in a.keys()&b),key=lambda p:(len(p),p))
state=identity
for i,j in path:state=state[:j]+(state[j]^state[i],)+state[j+1:]
assert state==rows and len(path)==base
print(json.dumps(dict(rows=rows,baseline=base,unsafe_prediction=base+1,path=path)))
