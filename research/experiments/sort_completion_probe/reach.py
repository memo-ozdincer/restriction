"""Conservative two-layer reachability constraints over true residual words."""
import gzip
import json
from collections import Counter, defaultdict
import numpy as np
from panel import Atlas
from analyze import window, joint
from cores import minimum


def graph_index(atlas):
    n = atlas.n
    mates = np.tile(np.arange(n), (len(atlas.layers),1))
    for i,layer in enumerate(atlas.layers):
        for a,b in layer:
            mates[i,a],mates[i,b] = b,a
    index = {}
    for source in range(n):
        first_mate = mates[:,source]
        for dest in range(n):
            ok = ((source == dest) | (first_mate[:,None] == dest) |
                  (mates[None,:,source] == dest) | (mates[:,first_mate].T == dest))
            packed = np.packbits(ok.ravel(), bitorder='little')
            index[source,dest] = int.from_bytes(packed.tobytes(),'little')
    return index


def support(atlas,index,words):
    words = set(words)
    need = {(i,i) for i in range(atlas.n)}
    for x in words:
        for i in range(atlas.n):
            y = x | (1 << i)
            if y in words and x != y:
                j = (atlas.goal[x] ^ atlas.goal[y]).bit_length()-1
                need.add((i,j))
    bounds_ok = True
    compatible = atlas.all
    for src,dest in need:
        compatible &= index[src,dest]
    for i in range(atlas.n):
        into = {s for s,d in need if d==i}
        out = {d for s,d in need if s==i}
        bounds_ok &= len(into)<=4 and len(out)<=4 and len(into|out)<=5
    return dict(bounds=bool(bounds_ok), structures=compatible.bit_count(), edges=sorted(need))


if __name__=='__main__':
    atlas = Atlas(8)
    index = graph_index(atlas)
    groups = defaultdict(list)
    for line in gzip.open('boundary5.jsonl.gz','rt'):
        r = json.loads(line)
        groups[tuple(r['by_weight'])].append(r)
    totals = Counter()
    cases = {}
    strongest = None
    nearest = None
    for group in groups.values():
        if len({bool(r['suffix_count']) for r in group}) != 2:
            continue
        for r in group:
            label = bool(r['suffix_count'])
            s = support(atlas,index,r['outputs'])
            assert (not label) or (s['structures'] >= r['suffix_count'] and s['bounds'])
            totals[f"feasible={label},bounds={s['bounds']},support={bool(s['structures'])}"] += 1
            if not label and s['structures']:
                for p in group:
                    if not p['suffix_count']:
                        continue
                    b,g = set(r['outputs']),set(p['outputs'])
                    distance = (len(b ^ g),abs(sum(window(8,x) for x in b)-sum(window(8,x) for x in g)),r['id'],p['id'])
                    if nearest is None or distance < nearest:
                        nearest = distance
                        common = joint(atlas,b & g).bit_count()
                        strongest = dict(negative=r,positive=p,support_negative=s,support_positive=support(atlas,index,g),
                                         lost=sorted(g-b),added=sorted(b-g),common_suffixes=common,
                                         min_cores=minimum(atlas,b),window_sum_delta=distance[1])
            if r['id'] in (1852,5744):
                cases[r['id']] = s
    print(json.dumps(dict(counts=totals,cases=cases,strongest=strongest),indent=2))
