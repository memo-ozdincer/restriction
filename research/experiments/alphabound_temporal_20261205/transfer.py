import itertools
import json
import random
import sys
import time
from functools import lru_cache
from pathlib import Path

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'alphabound_residual_20261205'))
import seven as ref

def assignment(rows,budget):
    n=len(rows)
    basis=tuple(1<<i for i in range(n))
    diff=tuple(a^b for a,b in zip(rows,basis))
    changed=[i for i,v in enumerate(diff) if v]
    k=budget-len(changed)
    if k<2 or 2*k>len(changed):return False
    missing=set(diff)-{0}-set(basis)-set(rows)
    if len(missing)!=2*k:return False
    for hosts in itertools.combinations(changed,k):
        temp=missing & {diff[i] for i in changed if i not in hosts}
        if len(temp)!=k or {diff[i] for i in hosts}!=missing-temp:continue
        for values in itertools.permutations(sorted(temp)):
            histories=[{basis[i],rows[i]} for i in range(n)]
            for i,x in zip(hosts,values):histories[i].add(x)
            for i,x in zip(hosts,values):
                controls=set.union(*(v for j,v in enumerate(histories) if j!=i))
                if (basis[i]^x) not in controls or (rows[i]^x) not in controls:break
            else:return False
    return True

def solve(root,ceiling,new):
    nodes=0
    @lru_cache(None)
    def baseline(m):
        return max(ref.missing(m),ref.lmc(m,True))
    def search(m,k,prev=None):
        nonlocal nodes
        nodes+=1
        if k<=3:return ref.goal.get(m,4)<=k
        if baseline(m)>k:return False
        mt=ref.transpose(m)
        if ref.host_prunes(m,k) or ref.host_prunes(mt,k):return False
        if new and (assignment(m,k) or assignment(mt,k)):return False
        return any(search(ref.move(m,g),k-1,g) for g in ref.gates if g!=prev)
    depth=next(k for k in range(ceiling+1) if search(root,k))
    return depth,nodes

def witness():
    rows=(18,1,16,9,21)
    start=tuple(1<<i for i in range(5))
    mt=tuple(sum(((x>>i)&1)<<j for j,x in enumerate(rows)) for i in range(5))
    assert assignment(rows,7) or assignment(mt,7)
    def paths(root):
        table={root:()};layer=[root]
        for _ in range(4):
            upcoming=[]
            for m in layer:
                for g in itertools.permutations(range(5),2):
                    v=ref.move(m,g)
                    if v not in table:
                        table[v]=table[m]+(g,);upcoming.append(v)
            layer=upcoming
        return table
    a,b=paths(start),paths(rows)
    answer=min((a[m]+b[m][::-1] for m in a.keys() & b.keys()),key=lambda p:(len(p),p))
    assert len(answer)==8
    m=start
    for g in answer:m=ref.move(m,g)
    assert m==rows
    return dict(rows=rows,path=answer,reject_forward=assignment(rows,7),reject_transpose=assignment(mt,7))

if __name__=='__main__':
    rng=random.Random(70509)
    deeper=[]
    while len(deeper)<16:
        path=rng.choices(ref.gates,k=9)
        if len({i for g in path for i in g})!=7:continue
        m=ref.identity
        for g in path:m=ref.move(m,g)
        deeper.append(m)
    report=dict(witness=witness(),sets=[])
    for cap,targets in ((7,ref.targets),(9,deeper)):
        arms=[]
        for new in (False,True,True,False):
            start=time.monotonic()
            scores=[solve(t,cap,new) for t in targets]
            arms.append(dict(saturation=new,seconds=time.monotonic()-start,nodes=sum(n for d,n in scores),
                             depths=[d for d,n in scores]))
        goal=ref.ball(ref.identity,cap//2)
        truth=[]
        for t in targets:
            front=ref.ball(t,cap//2)
            truth.append(min([cap]+[goal[m]+front[m] for m in front.keys() & goal.keys()]))
        assert all(a['depths']==truth for a in arms)
        report['sets'].append(dict(cap=cap,targets=targets,truth=truth,arms=arms))
    print(json.dumps(report))

