import itertools
import json
from pathlib import Path
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver

def split(pos, neg, cap, mode):
    pool=IDPool()
    sides=[[pool.id() for _ in range(28)] for _ in range(2)]
    with Solver(name='cadical195') as s:
        for side in sides:
            s.append_formula(CardEnc.atmost(side,bound=min(cap,len(side)),vpool=pool).clauses)
        obstacles = [[p&~n for p in pos] for n in neg] if mode=='AND' else [
            [p&~n for n in neg] for p in pos]
        for k, masks in enumerate(obstacles):
            guard=pool.id()
            if k==0: s.add_clause([guard]) # two child supports are interchangeable
            masks=set(masks)
            for mask in sorted(masks):
                if any(m!=mask and m&mask==m for m in masks): continue
                indices=[i for i in range(28) if mask & (1<<i)]
                for condition,side in zip([-guard,guard],sides):
                    s.add_clause([condition,*[side[i] for i in indices]])
        if s.solve():
            model=set(s.get_model())
            return [[i for i,v in enumerate(side) if v in model] for side in sides]
        return None

if __name__=='__main__':
    rows=[]
    for r in json.loads(Path('cones.json').read_text()):
        k=r['prefix']
        if k not in [7,8]: continue
        for i in range(28):
            p=[x for x in r['states'] if x.bit_count()==28-i]
            n=[x for x in r['states'] if x.bit_count()==27-i]
            for target in [12,13]:
                cap=1<<(target-k-1)
                supports={mode:split(p,n,cap,mode) for mode in ['AND','OR']}
                if target==13: assert any(v is not None for v in supports.values())
                rows.append(dict(prefix=k,channel=i,depth=target,supports=supports))
        failed=[t['channel'] for t in rows if t['prefix']==k and
                not any(v is not None for v in t['supports'].values())]
        print(k,failed,flush=True)
    Path('split.json').write_text(json.dumps(rows)+'\n')
