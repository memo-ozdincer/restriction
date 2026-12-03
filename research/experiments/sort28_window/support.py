"""Test if a partial monotone truth table factors across two width-limited supports."""
import itertools
import json
from pathlib import Path

def maximal_sides(required, n, cap):
    required = set(required)
    min_required = len(required)-cap
    for k in range(min_required, min(cap,len(required))+1):
        for r in itertools.combinations(required,k):
            for extra in itertools.combinations(set(range(n))-required,cap-k):
                yield sum(1<<i for i in (*r,*extra))

def factor(states, channel, required, cap, n=28):
    pos = [x for x in states if x.bit_count() >= n-channel]
    neg = [x for x in states if x.bit_count() < n-channel]
    # Dominated rows impose no stronger constraints.
    pos = [x for x in pos if not any(y != x and y&x==y for y in pos)]
    neg = [x for x in neg if not any(y != x and y&x==x for y in neg)]
    sides = list(maximal_sides(required,n,cap))
    needed = sum(1<<i for i in required)
    rows = []
    for mode in ['AND','OR']:
        obstacles = [[x & ~y for x in pos] for y in neg] if mode=='AND' else [
            [x & ~y for y in neg] for x in pos]
        sparse = []
        for obstacles_for_row in obstacles:
            unique=set(obstacles_for_row)
            sparse.append(sorted([m for m in unique if not any(k!=m and k&m==k for k in unique)],key=int.bit_count))
        can = {s:sum(1<<i for i,masks in enumerate(sparse) if all(m&s for m in masks)) for s in sides}
        full=(1<<len(sparse))-1
        pairs=0
        winner=None
        for a in sides:
            mandatory=needed & ~a
            spare=cap-mandatory.bit_count()
            for ext in itertools.combinations([i for i in range(n) if not (mandatory>>i)&1],spare):
                b=mandatory | sum(1<<i for i in ext)
                if b<a: continue
                pairs+=1
                if can[a] | can[b] == full:
                    winner=[a,b]
                    break
            if winner: break
        rows.append(dict(mode=mode, considered=pairs, witness=winner))
    return dict(channel=channel, minimal_positive=len(pos), maximal_negative=len(neg),modes=rows)

if __name__=='__main__':
    src=next(r for r in json.loads(Path('cones.json').read_text()) if r['prefix']==8)
    records=[]
    for i,d in enumerate(src['dependencies']):
        if len(d)==15:
            row=factor(src['states'],i,list(map(int,d)),8)
            print(row,flush=True)
            records.append(row)
    Path('supports.json').write_text(json.dumps(records,indent=1)+'\n')
