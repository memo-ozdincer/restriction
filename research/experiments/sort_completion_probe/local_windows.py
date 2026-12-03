"""Project a set of obligations into a contiguous interval between sorted flanks."""
from collections import Counter, defaultdict
import gzip
import json

from analyze import joint
from panel import Atlas
from reach import graph_index, support


def witness(n,words,atlases):
    for width in range(2,n+1):
        atlas = atlases[width]
        mask = (1 << width)-1
        for first in range(n-width+1):
            low = (1<<first)-1
            high = ((1<<n)-1) ^ ((1<<(first+width))-1)
            restricted = [(x>>first)&mask for x in words if x&low == 0 and x&high == high]
            if not joint(atlas,restricted):
                return dict(width=width, first=first, projected=sorted(restricted))
    return None


if __name__ == '__main__':
    atlases = {n:Atlas(n) for n in range(2,9)}
    a = atlases[8]
    index = graph_index(a)
    groups = defaultdict(list)
    for line in gzip.open('boundary5.jsonl.gz','rt'):
        row = json.loads(line)
        groups[tuple(row['by_weight'])].append(row)
    results = []
    n_pos = 0
    for group in groups.values():
        if len({bool(r['suffix_count']) for r in group}) != 2:
            continue
        for r in group:
            proof = witness(8,r['outputs'],atlases)
            assert bool(r['suffix_count']) == (proof is None)
            if proof:
                results.append(dict(id=r['id'],reach=bool(support(a,index,r['outputs'])['structures']),**proof))
            else:
                n_pos += 1
    small_cube = [4,5,6,7]  # (a,b,1,0) under little-endian wire convention
    cube_by_mask = {str(bits):joint(atlases[4],[x for i,x in enumerate(small_cube) if bits & (1<<i)]).bit_count()
                    for bits in range(16)}
    print(json.dumps(dict(positive_controls=n_pos,
                          histogram=Counter(r['width'] for r in results),
                          pass_reach_histogram=Counter(r['width'] for r in results if r['reach']),
                          rows=results, four_wire_layers=len(atlases[4].layers),
                          cube_suffixes_by_subset_mask=cube_by_mask), indent=2))
