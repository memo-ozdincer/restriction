"""Certify larger ordered-routing costs from exact four-wire cost projections."""
import gzip
import json
import math
from collections import deque
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csc_matrix
from run import layout_graph


def compile_table():
    pos, adjacent = layout_graph(4)
    pairs = list(combinations(range(4),2))
    zero = np.zeros(len(pos),dtype=np.int16)
    rows = [zero]
    ids = {zero.tobytes():0}
    transitions = []
    for suffix in rows:
        transitions.append([])
        for a,b in pairs:
            dist = abs(pos[:,a]-pos[:,b])
            value = np.where(dist==1,suffix,1000)
            legal = dist[adjacent]<dist[:,None]
            for _ in range(2):
                value = np.minimum(value,np.where(legal,value[adjacent]+1,1000).min(1))
            assert (value[:,None] <= value[adjacent]+1).all()
            offset = int(value.min())
            normalized = (value-offset).astype(np.int16)
            key = normalized.tobytes()
            if key not in ids:
                ids[key] = len(rows)
                rows.append(normalized)
            transitions[-1].append((ids[key],offset))
    assert len(rows)==592
    return pairs,np.asarray(transitions),np.asarray(rows)[:,0]


def original_bfs(n, pairs, jit):
    """Uniform-cost explicit search over (gate index, physical layout)."""
    q=deque([(0,0,tuple(range(n)))])
    seen=set()
    while q:
        cost,i,line=q.popleft()
        if (i,line) in seen:
            continue
        seen.add((i,line))
        if i==len(pairs):
            return cost
        a,b=pairs[i]
        distance=abs(line.index(a)-line.index(b))
        if distance==1:
            q.appendleft((cost,i+1,line))
        for k in range(n-1):
            s=list(line)
            s[k],s[k+1]=s[k+1],s[k]
            if not jit or abs(s.index(a)-s.index(b))<distance:
                q.append((cost+1,i,tuple(s)))


def lower(n, events, table):
    small,trans,finish=table
    ids={p:i for i,p in enumerate(small)}
    subsets=list(combinations(range(n),4))
    costs=[]
    for subset in subsets:
        local={q:i for i,q in enumerate(subset)}
        state=offset=0
        for a,b in reversed(events):
            if a in local and b in local:
                pair=tuple(sorted((local[a],local[b])))
                state,inc=trans[state,ids[pair]]
                offset+=int(inc)
        costs.append(int(offset+finish[state]))
    pairs=list(combinations(range(n),2))
    pair_id = {p:i for i,p in enumerate(pairs)}
    row_ids = [pair_id[p] for s in subsets for p in combinations(s,2)]
    col_ids = np.repeat(np.arange(len(subsets)),6)
    incidence = csc_matrix((np.ones(len(row_ids), dtype=np.int64),(row_ids,col_ids)), shape=(len(pairs),len(subsets)))
    opt=linprog(-np.array(costs),A_ub=incidence,b_ub=np.ones(len(pairs)),bounds=(0,None))
    assert opt.success
    weights=np.floor(np.maximum(0,opt.x)*1000000+0.00001).astype(np.int64)
    denominator=max(1000000,int((incidence@weights).max()))
    certified=Fraction(int(weights@np.array(costs)),denominator)
    return dict(single=max(costs),bound=math.ceil(certified),
                rational=str(certified),uniform=math.ceil(Fraction(sum(costs),math.comb(n-2,2))),
                active=[(s,v,int(w),denominator) for s,v,w in zip(subsets,costs,weights) if w])


if __name__=='__main__':
    here=Path(__file__).parent
    table=compile_table()
    rows=json.load(gzip.open(here/'meeting.json.gz'))
    exact={r['name']:r['free']['swaps'] for r in json.load(gzip.open(here/'routes.json.gz'))['rows'] if 'free' in r}
    out=[]
    for row in rows:
        if 'sabre' not in row or row['width']<4:
            continue
        n=row['width']
        events=row['interactions']
        cert=lower(n,events,table)
        geometric=max([abs(a-b)-1 for a,b in events]+[0])
        cert.update(name=row['name'],width=n,distance=geometric,known=exact.get(row['name']),
                    upper=row['h4']['cost'])
        assert max(geometric,cert['bound']) <= exact.get(row['name'],row['h4']['cost'])
        out.append(cert)
    boundary=json.loads((here/'boundary.json').read_text())[-1]
    costs=[original_bfs(5,boundary['sequence'],arm) for arm in [False,True]]
    assert costs==[3,4]
    (here/'certificates.json').write_text(json.dumps(dict(verified_shortest=costs,rows=out),indent=1)+'\n')
    print([(r['name'],r['distance'],r['single'],r['bound'],r['known'],r['upper']) for r in out])
