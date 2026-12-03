"""Replay exact projection using tuples, giving legal paths for proper subsets."""

import itertools
import json
from collections import deque
from trace import parse, source, moves, walk, folder


def solve(f, b, g, p):
    def rep(bb, pp):
        return bb, min(walk(f, bb, pp))

    first = rep(b, p)
    par = {first: None}
    q = deque([first])
    last = None
    while q:
        here = q.popleft()
        if here[0] <= g:
            last = here
            break
        for action, nb, np in moves(f, *here):
            v = rep(nb, np)
            if v in par:
                continue
            par[v] = (here, action)
            q.append(v)
    out = []
    path = last
    while path is not None and par[path] is not None:
        path, action = par[path]
        out.append(action)
    return dict(solved=last is not None, visited=len(par), actions=out[::-1])


def main():
    f, b, g, p = parse((source / "snapshot/restricted/snapshot.xsb").read_text())
    blockers = {(1, 3)}
    triple = {(2, 3), (2, 4), (1, 5)}
    rows = []
    for k in (1, 2, 3):
        for keep in itertools.combinations(triple, k):
            rows.append(
                dict(
                    frozen=sorted(blockers),
                    kept=sorted(keep),
                    **solve(f - blockers, frozenset(keep), g - blockers, p),
                )
            )
    rows.append(
        dict(frozen=[], kept=sorted(triple), **solve(f, frozenset(triple), g, p))
    )
    assert all(r["solved"] for r in rows if len(r["kept"]) < 3)
    assert not rows[-2]["solved"] and rows[-1]["solved"]
    (folder / "minimal.json").write_text(json.dumps(rows, indent=1) + "\n")
    print([(len(r["kept"]), r["visited"], r["solved"]) for r in rows])


if __name__ == "__main__":
    main()
