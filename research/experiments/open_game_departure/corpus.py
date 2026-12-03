"""Prospective screen of the unmodified public level corpus with the exact geometric witness."""

import hashlib
import json
import sys
from pathlib import Path

from trace import folder, path, source

sys.path.insert(0, str(source))
from prepare import canonical, read_xsb, transform


def matches(floor, boxes, goals, player):
    out = []
    for x, y in boxes:
        for dx, dy in [(0, -1), (1, 0), (0, 1), (-1, 0)]:
            if (x + dx, y + dy) not in boxes or (x - dx, y - dy) in floor:
                continue
            for side in [-1, 1]:
                vx, vy = -side * dy, side * dx
                near = (x + vx, y + vy)
                far = (x + 2 * vx, y + 2 * vy)
                mid = (x + vx + dx, y + vy + dy)
                if (
                    mid not in boxes
                    or far not in boxes
                    or near not in floor
                    or mid in goals
                    or far in goals
                    or player == near
                ):
                    continue
                if any(
                    p in floor
                    for p in [
                        (x - vx, y - vy),
                        (near[0] - dx, near[1] - dy),
                        (far[0] - dx, far[1] - dy),
                    ]
                ):
                    continue
                out.append(dict(corner=[x, y], across=[dx, dy], inward=[vx, vy]))
    return out


def corpus(root):
    files = sorted(root.glob("*.xsb"))
    records = []
    samples = 0
    failures = []
    hashes = {}
    for f in files:
        hashes[f.name] = hashlib.sha256(f.read_bytes()).hexdigest()
        for i, rows in enumerate(read_xsb(f), 1):
            try:
                fields = canonical(rows)
            except (AssertionError, ValueError) as ex:
                failures.append([f.name, i, str(ex)])
                continue
            samples += 1
            results = matches(*fields)
            if results:
                records.append(dict(file=f.name, level=i, patterns=results))
    return dict(files=hashes, boards_screened=samples, hits=records, skipped=failures)


if __name__ == "__main__":
    f, g, steps = path()
    first = []
    for frame in range(8):
        trans = lambda v: {transform(p, frame) for p in v}
        ff, gg = trans(f), trans(g)
        flagged = [
            step
            for step, tick, action, b, p in steps
            if matches(ff, trans(b), gg, transform(p, frame))
        ]
        assert flagged == list(range(27, 108))
        first.append(flagged[0])
    result = corpus(Path(sys.argv[1]))
    result["donor_first_by_symmetry"] = first
    (folder / "corpus.json").write_text(json.dumps(result, indent=1) + "\n")
    print(
        len(result["files"]),
        result["boards_screened"],
        len(result["hits"]),
        len(result["skipped"]),
    )
