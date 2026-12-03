"""Replay the source donor and diagnose native legal pushes."""

import collections
import json
import subprocess
import tempfile
from pathlib import Path

folder = Path(__file__).resolve().parent
source = folder.parent / "moonshot_council_20261203/sokoban_pilot"
dirs = [(0, -1), (1, 0), (0, 1), (-1, 0)]


def plus(a, b):
    return (a[0] + b[0], a[1] + b[1])


def parse(text):
    floors = set()
    boxes = set()
    goals = set()
    for y, line in enumerate(text.splitlines()):
        for x, c in enumerate(line):
            if c == "#":
                continue
            v = x, y
            floors.add(v)
            if c in "$*":
                boxes.add(v)
            if c in ".+*":
                goals.add(v)
            if c in "@+":
                player = v
    return floors, frozenset(boxes), goals, player


def render(f, b, g, p):
    def sym(v):
        if v not in f:
            return "#"
        if v == p:
            return "+" if v in g else "@"
        if v in b:
            return "*" if v in g else "$"
        return "." if v in g else " "

    return "\n".join("".join(sym((x, y)) for x in range(8)) for y in range(16)) + "\n"


def walk(f, b, p):
    out = {p}
    queue = [p]
    for u in queue:
        for d in dirs:
            v = plus(u, d)
            if v in f and v not in b and v not in out:
                out.add(v)
                queue.append(v)
    return out


def moves(f, b, p):
    r = walk(f, b, p)
    for u in sorted(b):
        for i, d in enumerate(dirs):
            v = plus(u, d)
            back = (u[0] - d[0], u[1] - d[1])
            if back in r and v in f and v not in b:
                yield dict(box=u, dir="URDL"[i]), (b - {u}) | {v}, u


def path():
    f, b, g, p = parse((source / "boards/641/frame1.xsb").read_text())
    acts = (source / "snapshot/restricted/prefix.txt").read_text().strip()
    rows = [(0, 0, None, b, p)]
    for tick, c in enumerate(acts, 1):
        d = dirs["urdl".index(c.lower())]
        u = plus(p, d)
        assert u in f and (u in b) == c.isupper()
        if c.isupper():
            v = plus(u, d)
            assert v in f and v not in b
            b = (b - {u}) | {v}
            rows.append((len(rows), tick, dict(box=u, dir=c), b, u))
        p = u
    sf, sb, sg, sp = parse((source / "snapshot/restricted/snapshot.xsb").read_text())
    assert (f, b, g, p) == (sf, sb, sg, sp)
    return f, g, rows


def audit(f, b, g, p, scratch):
    scratch.write_text(render(f, b, g, p))
    text = subprocess.check_output(
        ["/tmp/open-sok-project", str(scratch), "3", "2000000"], text=True
    )
    l = text.splitlines()
    frozen = list(map(int, l[0].split()[1:]))
    if l[1] == "dead fixed":
        return dict(frozen=frozen, dead=True, reason="frozen_offgoal")
    stats = dict(zip(l[1].split()[::2], map(int, l[1].split()[1::2])))
    return dict(
        frozen=frozen,
        dead=bool(stats["exhausted"] and stats["remaining"]),
        stats=stats,
        missing=[list(map(int, line.split()[1:])) for line in l[2:]],
    )


if __name__ == "__main__":
    f, g, pathrows = path()
    trace = []
    first = None
    siblings = []
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t) / "board"
        for step, tick, action, b, p in pathrows:
            row = audit(f, b, g, p, tmp)
            trace.append(
                dict(step=step, tick=tick, action=action, occupied=len(b & g), **row)
            )
            if row["dead"] and first is None:
                first = step
                if step:
                    _, _, _, prev, pl = pathrows[step - 1]
                    for a, nb, np in moves(f, prev, pl):
                        siblings.append(
                            dict(
                                action=a,
                                occupied=len(nb & g),
                                **audit(f, nb, g, np, tmp),
                            )
                        )
    (folder / "trace.json").write_text(
        json.dumps(dict(trace=trace, first=first, siblings=siblings), indent=1) + "\n"
    )
    print(
        "first",
        first,
        "reports",
        len(trace),
        "siblings",
        [(r["action"], r["dead"]) for r in siblings],
        "failure counts",
        sum(r["dead"] for r in trace),
    )
