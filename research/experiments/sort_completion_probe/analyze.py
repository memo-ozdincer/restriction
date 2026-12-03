"""Identify conflicting obligations and a nearby exact positive control."""
import collections
import gzip
import itertools
import json
from panel import Atlas


def joint(atlas, words):
    mask = atlas.all
    for x in words:
        mask &= atlas.bits[x]
    return mask


def window(n, x):
    bits = [(x >> i) & 1 for i in range(n)]
    first = next((i for i,b in enumerate(bits) if b), n)
    last = max((i for i,b in enumerate(bits) if not b), default=-1)
    return max(0, last+1-first)


def analyze(n, path=None):
    atlas = Atlas(n)
    with gzip.open(path or f'panel{n}.jsonl.gz', 'rt') as f:
        rows = [json.loads(line) for line in f]
    unique = {}
    for r in rows:
        unique.setdefault(tuple(r['outputs']), r)
    profiles = collections.defaultdict(list)
    for words,r in unique.items():
        profiles[tuple(r['by_weight'])].append(r)
    mixed = [group for group in profiles.values() if {bool(r['suffix_count']) for r in group} == {True, False}]
    ctr = collections.Counter()
    best = None
    nearest = None
    for group in mixed:
        pos = [r for r in group if r['suffix_count']]
        for r in group:
            if r['suffix_count']:
                continue
            state = r['outputs']
            masks = [joint(atlas,[x for x in state if x.bit_count()==w]) for w in range(n+1)]
            if not all(masks):
                continue
            ctr['every_weight_possible'] += 1
            for p in pos:
                sym = len(set(state) ^ set(p['outputs']))
                delta = abs(sum(window(n,x) for x in state)-sum(window(n,x) for x in p['outputs']))
                rank = (sym,delta,r['id'],p['id'])
                if nearest is None or rank < nearest:
                    nearest = rank
                    best = r,p,masks
    if best is None:
        for group in mixed:
            for r in group:
                if r['suffix_count']:
                    continue
                for p in group:
                    if not p['suffix_count']:
                        continue
                    state = r['outputs']
                    sym = len(set(state) ^ set(p['outputs']))
                    delta = abs(sum(window(n,x) for x in state)-sum(window(n,x) for x in p['outputs']))
                    rank = (sym,delta,r['id'],p['id'])
                    if nearest is None or rank < nearest:
                        nearest = rank
                        masks = [joint(atlas,[x for x in state if x.bit_count()==w]) for w in range(n+1)]
                        best = r,p,masks
    case = None
    if best:
        r,p,masks = best
        # Deterministic deletion until every remaining individual constraint is essential.
        core = list(r['outputs'])
        for x in r['outputs']:
            smaller = [y for y in core if y != x]
            if not joint(atlas,smaller):
                core = smaller
        assert not joint(atlas,core)
        reduced = [joint(atlas,[y for y in core if y!=x]).bit_count() for x in core]
        assert all(reduced)
        case = dict(failing=r, passing=p, wordset_symmetric_difference=nearest[0],
                    window_sum_delta=nearest[1], suffixes_per_weight=[m.bit_count() for m in masks],
                    core=core, suffixes_after_omitting_each=reduced)
    counts = dict(prefixes=len(rows), positive_prefixes=sum(r['suffix_count']>0 for r in rows),
                  unique_residuals=len(unique), positive_residuals=sum(r['suffix_count']>0 for r in unique.values()),
                  profiles=len(profiles), mixed_profiles=len(mixed),
                  distinct_residuals_in_mixed=sum(map(len,mixed)),
                  negative_in_mixed=sum(sum(not r['suffix_count'] for r in g) for g in mixed),
                  every_weight_possible_in_mixed=ctr['every_weight_possible'])
    print(n, counts, nearest)
    return dict(counts=counts,case=case)


if __name__ == '__main__':
    with open('findings.json','w') as f:
        json.dump({n:analyze(n) for n in (6,8)},f,indent=2)
    with open('boundary_findings.json','w') as f:
        json.dump({d:analyze(8,f'boundary{d}.jsonl.gz') for d in (4,5)},f,indent=2)
