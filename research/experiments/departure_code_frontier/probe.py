import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import time

import numpy as np

SEED = [int(s[::-1],2) for s in Path('seed.txt').read_text().split()]
assert len(set(SEED)) == 40
assert all(w.bit_count()==7 for w in SEED)
assert all((x ^ y).bit_count()>=10 for x,y in itertools.combinations(SEED,2))
words = np.memmap('/tmp/rrl-frontier-words.bin',dtype=[('w','<u4'),('m','<u8')],mode='r')
assert len(words)==math.comb(28,7)
LIMIT=100000

def orbit_masks(a,b):
    def shift(w):
        y=w & (7<<25)
        for i in range(25):
            if (w>>i)&1:
                y|=1<<(5*((i//5+a)%5)+((i%5+b)%5))
        return y
    seen=set()
    groups=[]
    for w in SEED:
        if w in seen: continue
        group=[]
        while w not in seen:
            seen.add(w)
            group.append(SEED.index(w))
            w=shift(w)
        if len(group)==5: groups.append(sum(1<<i for i in group))
    return groups

def cliques(ws, target, limit=LIMIT):
    # All target-size replies or a checked truncation. Coloring bounds clique size.
    graph=[sum(1<<j for j,y in enumerate(ws) if (x&y).bit_count()<=2) for x in ws]
    calls=0
    solutions=[]
    def visit(allowed, chosen):
        nonlocal calls
        if calls>=limit: return
        calls+=1
        if len(chosen)==target:
            solutions.append(tuple(ws[i] for i in chosen)); return
        order=[]; bounds=[]; remaining=allowed; color=0
        while remaining:
            color+=1; available=remaining
            while available:
                bit=available & -available
                i=bit.bit_length()-1
                order.append(i); bounds.append(color)
                remaining ^= bit
                available &= ~bit & ~graph[i]
        for i,bound in zip(reversed(order),reversed(bounds)):
            if len(chosen)+bound<target or calls>=limit: return
            visit(allowed&graph[i],chosen+[i])
            allowed &= ~(1<<i)
    visit((1<<len(ws))-1,[])
    return solutions,calls,calls<limit

def process(mask, removed):
    ws=list(map(int,words['w'][(words['m'] & np.uint64(((1<<40)-1)^mask))==0]))
    assert set(removed).issubset(ws)
    result=dict(mask=mask,available=len(ws))
    for target in [len(removed)+1,len(removed)]:
        solutions,calls,done=cliques(ws,target)
        result[str(target)]=dict(count=len(solutions),calls=calls,exhaustive=done,
                                 examples=[list(x) for x in solutions[:2]],
                                 min_retained=min((len(set(x)&set(removed)) for x in solutions),default=None))
        if target>len(removed) and solutions: break
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--orbits',type=int,default=2)
    args=parser.parse_args(); r=args.orbits
    structured=sorted({sum(s) for a,b in [(0,1),*[(1,j) for j in range(5)]]
                       for s in itertools.combinations(orbit_masks(a,b),r)})
    controls=set()
    rng=random.Random(20261203+r-2)
    while len(controls)<len(structured):
        mask=sum(1<<i for i in rng.sample(range(40),5*r))
        if mask not in structured: controls.add(mask)
    start=time.perf_counter()
    with open(f'radius{5*r}.jsonl','w') as f:
        for arm,masks in [('orbit',structured),('random',sorted(controls))]:
            for mask in masks:
                removed=[x for i,x in enumerate(SEED) if (mask>>i)&1]
                row=process(mask,removed)
                f.write(json.dumps(dict(arm=arm,**row))+'\n');f.flush()
            print(arm,len(masks),time.perf_counter()-start,flush=True)
