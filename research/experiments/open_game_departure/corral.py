"""Independent coordinate-level deadlock certificate on the full game projection."""

import json
from pathlib import Path
from trace import moves, parse, source

f, b, g, p = parse((source / "snapshot/restricted/snapshot.xsb").read_text())
wallbox = (1, 3)
triple = frozenset({(2, 3), (2, 4), (1, 5)})
assert (wallbox in b and wallbox in g) and triple <= b
assert (0, 3) not in f and (1, 2) not in f
floor = f - {wallbox}


def frozen(boxes):
    remaining = set(boxes)
    while True:
        free = floor - remaining
        removable = {
            v
            for v in remaining
            if ((v[0] - 1, v[1]) in free and (v[0] + 1, v[1]) in free)
            or ((v[0], v[1] - 1) in free and (v[0], v[1] + 1) in free)
        }
        if not removable:
            return remaining
        remaining -= removable


results = []
for action, new, pl in moves(floor, triple, p):
    locked = frozen(new)
    assert locked - g
    results.append(
        dict(first=action, locked=sorted(locked), offgoal=sorted(locked - g))
    )
assert len(results) == 2
# Directly confirm the simplest one-box witness for both children without relying on the iterative test.
for row in results:
    immobile = set(map(tuple, row["locked"]))
    for action, _, _ in moves(floor, frozenset(immobile), p):
        raise AssertionError(action)
print(results)
Path("corral.json").write_text(json.dumps(results, indent=1) + "\n")
