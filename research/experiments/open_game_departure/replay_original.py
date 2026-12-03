"""Use the original benchmark's orientation and the earlier independent native auditor."""

import gzip
import json
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
prior = folder.parent / "moonshot_council_20261203/sokoban_pilot"
sys.path.insert(0, str(prior))
from run import map_moves, replay

board = (prior / "boards/641/original.xsb").read_text().splitlines()
prefix = (prior / "snapshot/restricted/prefix.txt").read_text().strip()
out = {}
solved, pushes, trace = replay(board, map_moves(prefix, 1))
assert (solved, pushes, trace[-1]) == (False, 107, [107, 25])
out["donor"] = {
    "moves": len(prefix),
    "pushes": pushes,
    "goals_at_push_27": trace[26][1],
    "last_goals": trace[-1][1],
}
rows = json.loads(gzip.decompress((folder / "native.json.gz").read_bytes()))
counts = {"best": 0, "entry_prefix": 0, "complete": 0}
for r in rows:
    for what, suffix in [
        ("best", r.get("best", {}).get("actions")),
        ("entry_prefix", ""),
        ("complete", r["solver"]["solution"] if r["solver"]["solved"] else None),
    ]:
        if suffix is None:
            continue
        actions = map_moves(r["entry_prefix"] + suffix, 1)
        solved, pushes, trace = replay(board, actions)
        if what == "best":
            assert not solved and trace[-1][1] == r["best"]["on"]
        elif what == "complete":
            assert solved
        counts[what] += 1
out["native_replays"] = counts
(folder / "original_replay.json").write_text(json.dumps(out, indent=2) + "\n")
