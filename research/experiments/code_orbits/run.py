"""Construct binary codes with a fixed minimum distance of four."""
import itertools
import json
import platform
import random
import time

N = 1024
ALL = (1 << N) - 1
WORDS = list(range(N))
BAD = [v for v in WORDS if v.bit_count() < 4]
COMPAT = [ALL ^ sum(1 << (v ^ d) for d in BAD) for v in WORDS]


def build(groups):
    masks = [sum(1 << x for x in g) for g in groups]
    adj = []
    for g in groups:
        allowed = ALL
        for x in g:
            allowed &= COMPAT[x]
        adj.append(sum(1 << j for j, m in enumerate(masks) if m & allowed == m))
    return adj


def search(groups, neighbors, count, rng):
    best = []
    histogram = {}
    for _ in range(count):
        active = (1 << len(groups)) - 1
        code = []
        while active:
            choices = []
            remaining = active
            while remaining:
                bit = remaining & -remaining
                i = bit.bit_length() - 1
                choices.append(((active & neighbors[i]).bit_count(), i))
                remaining ^= bit
            high = max(score for score, _ in choices)
            i = rng.choice([i for score, i in choices if score == high])
            code.extend(groups[i])
            active &= neighbors[i]
        histogram[len(code)] = histogram.get(len(code), 0) + 1
        if len(code) > len(best):
            best = code
    return dict(words=best, histogram=histogram)


def draw(rng):
    order = rng.sample(range(10), 10)
    shift = rng.randrange(N)
    images = [0] * N
    perm = [0] * 10
    for j, pos in enumerate(order):
        perm[pos] = 1 << order[(j // 5) * 5 + (j + 1) % 5]
    for v in range(1, N):
        bit = v & -v
        images[v] = images[v ^ bit] ^ perm[bit.bit_length()-1]
    return [images[x ^ shift] ^ shift for x in WORDS]


def quotient(images):
    seen = set()
    groups = []
    for x in WORDS:
        if x in seen:
            continue
        g = []
        while x not in seen:
            seen.add(x)
            g.append(x)
            x = images[x]
        if all((x ^ y).bit_count() >= 4 for x, y in itertools.combinations(g, 2)):
            groups.append(g)
    return groups


def trial(seed):
    rng = random.Random(seed)
    words = [[x] for x in WORDS]
    start = time.monotonic()
    incumbent = search(words, COMPAT, 1, rng)['words']
    moves = [draw(rng) for _ in range(128)]
    scores = [sum(g[x] in incumbent for x in incumbent) for g in moves]
    ranked = sorted(range(128), key=scores.__getitem__, reverse=True)[:8]
    random_ids = rng.sample(range(128), 8)
    setup = time.monotonic() - start
    results = {}
    for arm, ids in [('random', random_ids), ('ranked', ranked)]:
        start = time.monotonic()
        runs = []
        for i in ids:
            groups = quotient(moves[i])
            r = search(groups, build(groups), 16, random.Random(seed*1000+i))
            runs.append(dict(index=i, overlap=scores[i], **r))
        results[arm] = dict(seconds=time.monotonic()-start, runs=runs)
    start = time.monotonic()
    direct = search(words, COMPAT, 128, random.Random(seed))
    return dict(seed=seed, incumbent=incumbent, setup_seconds=setup, **results,
                direct=dict(seconds=time.monotonic()-start, **direct))


if __name__ == '__main__':
    results = [trial(s) for s in range(4)]
    print(json.dumps(dict(platform=platform.platform(), trials=results), indent=2))
