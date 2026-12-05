"""Lower bounds from projecting and transposing linear circuits."""
from functools import reduce
from operator import or_
from itertools import combinations
from pathlib import Path
import gzip,json


def transpose(rows,n):
    return tuple(sum(((x>>j)&1)<<i for i,x in enumerate(rows)) for j in range(n))


def normalize(rows):
    rows = sorted({x for x in rows if x.bit_count()>1})
    active = reduce(or_,rows,0)
    keep = [i for i in range(active.bit_length()) if active>>i&1]
    if active==(1<<len(keep))-1: return tuple(rows)
    return tuple(sum(((x>>i)&1)<<j for j,i in enumerate(keep)) for x in rows)


def choices(rows):
    n = max(rows,default=0).bit_length()
    for flip in (False,True):
        orient = normalize(transpose(rows,n)) if flip else rows
        delta = n-len(rows) if flip else 0
        if flip: yield ('T',-1),orient,delta
        for i in range(max(orient,default=0).bit_length()):
            child = normalize(x & ~(1<<i) for x in orient)
            yield ('TD' if flip else 'D',i),child,delta+max(1,len(orient)-len(child))


def lower(rows):
    return max(len(rows),max((r.bit_count()-1 for r in rows),default=0))


def check_small():
    table = {}
    for raw in gzip.open('xor5.tsv.gz','rt'):
        rows,v = raw.rstrip('\n').split('\t')
        table[tuple(map(int,rows.split()))]=int(v)
    checked = 0
    for idx,(rows,opt) in enumerate(table.items()):
        if idx%103: continue
        for _,child,delta in choices(normalize(rows)):
            if child in table:
                assert opt >= table[child]+delta
                checked+=1
    return checked


def beam(initial):
    initial = normalize(initial)
    frontier = {initial:(0,[])}
    best = (lower(initial),[])
    for depth in range(64):
        candidates = {}
        for rows,(offset,path) in frontier.items():
            if not rows: continue
            for op,child,gain in choices(rows):
                if child==rows or (op[0]=='T' and path and path[-1][0]=='T'): continue
                value = offset+gain
                if child not in candidates or candidates[child][0]<value:
                    candidates[child]=(value,path+[op])
                    if value+lower(child)>best[0]:
                        best=(value+lower(child),path+[op])
        if not candidates: break
        def priority(key):
            score = candidates[key][0]+lower(key)
            # Prefer residuals with high remaining dimension and few incidences.
            return score,max(key,default=0).bit_length(),-sum(x.bit_count() for x in key)
        frontier = {k:candidates[k] for k in sorted(candidates,key=priority,reverse=True)[:24]}
    rows = initial
    offset = 0
    for op in best[1]:
        rows,delta = next((c,d) for a,c,d in choices(rows) if a==op)
        offset+=delta
    assert offset+lower(rows)==best[0]
    return dict(lower=best[0],path=best[1],offset=offset,leaf=rows)


def mix(word):
    x = list(word.to_bytes(4,'little'))
    def twice(a): return ((a<<1)&255) ^ (0x1b if a&128 else 0)
    return int.from_bytes([twice(a)^twice(b)^b^c^d for a,b,c,d in
                           (x[i:]+x[:i] for i in range(4))],'little')


if __name__=='__main__':
    assert mix(0x455313db)==0xbca14d8e
    rows = transpose([mix(1<<i) for i in range(32)],32)
    print(json.dumps(dict(small_inequalities=check_small(),original=rows,**beam(rows))))
