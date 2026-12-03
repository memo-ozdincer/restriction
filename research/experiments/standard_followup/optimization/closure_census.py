"""Exhaust all legal fourth words on hamming8-4 with one codeword fixed to zero."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import json


def main():
    neighbors = [sum(1 << b for b in range(256) if (a ^ b).bit_count() >= 4)
                 for a in range(256)]
    groups = defaultdict(Counter)
    for a, b in combinations(range(1, 256), 2):
        distances = tuple(sorted((a.bit_count(), b.bit_count(), (a ^ b).bit_count())))
        if distances[0] < 4:
            continue
        counts = groups[distances]
        counts["triples"] += 1
        candidates = neighbors[0] & neighbors[a] & neighbors[b]
        closure = a ^ b
        assert candidates & (1 << closure)
        remaining = candidates
        while remaining:
            bit = remaining & -remaining
            word = bit.bit_length() - 1
            kind = "closure" if word == closure else "other"
            counts[kind] += 1
            counts[kind + "_dead"] += (candidates & neighbors[word]) == 0
            remaining ^= bit
    totals = Counter()
    for counts in groups.values():
        totals.update(counts)
    result = dict(total=totals, orbits={"-".join(map(str, k)): v for k, v in sorted(groups.items())})
    Path(__file__).with_name("closure_census.json").write_text(json.dumps(result, indent=2)+"\n")
    print(totals)


if __name__ == "__main__":
    main()
