"""Compute minimum cardinality unsortable subsets after deduplicating vacuous inputs."""
from collections import Counter, defaultdict
import gzip
import itertools
import json

from analyze import joint
from panel import Atlas


def minimum(atlas, words):
    active = [x for x in words if atlas.goal[x] != x]
    for size in range(1,len(active)+1):
        failing = [subset for subset in itertools.combinations(active,size)
                   if not joint(atlas, subset)]
        if failing:
            return failing
    raise AssertionError('Expected infeasible residual')


if __name__ == '__main__':
    atlas = Atlas(8)
    groups = defaultdict(list)
    with gzip.open('boundary5.jsonl.gz','rt') as f:
        for line in f:
            row = json.loads(line)
            groups[tuple(row['by_weight'])].append(row)
    rows = []
    for group in groups.values():
        if all(bool(row['suffix_count']) for row in group) or not any(row['suffix_count'] for row in group):
            continue
        for row in group:
            if row['suffix_count']:
                continue
            cores = minimum(atlas,row['outputs'])
            rows.append(dict(id=row['id'], minimum=len(cores[0]), n_minimum=len(cores), first=cores[0]))
    case = json.load(open('boundary_findings.json'))['5']['case']
    good = set(case['passing']['outputs'])
    bad = set(case['failing']['outputs'])
    match = dict(shared=len(good & bad), shared_suffixes=joint(atlas,good & bad).bit_count(),
                 good_only=sorted(good-bad), bad_only=sorted(bad-good))
    # Establish the actual remaining depths for this pair, beyond the binary label.
    assert not any(all(atlas.images[i][x] == atlas.goal[x] for x in good) for i in range(len(atlas.layers)))
    for i, layer in enumerate(atlas.layers):
        suffix = joint(atlas,atlas.advance(bad,i))
        if suffix:
            k = (suffix & -suffix).bit_length() - 1
            j,l = divmod(k,len(atlas.layers))
            image = list(bad)
            for index in (i,j,l):
                image = atlas.advance(image,index)
            assert all(atlas.goal[x] == x for x in image)
            match['failing_three_layer_witness'] = [layer,atlas.layers[j],atlas.layers[l]]
            break
    assert 'failing_three_layer_witness' in match
    print(json.dumps(dict(histogram=Counter(row['minimum'] for row in rows),
                          matched=match,rows=rows),indent=2))
