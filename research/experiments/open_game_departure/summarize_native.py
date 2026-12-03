"""Report the registered unit of analysis, preserving raw per-seed outcomes."""

import gzip
import json
from pathlib import Path
from collections import Counter
from statistics import median

folder = Path(__file__).parent
rows = json.loads(gzip.decompress((folder / "native.json.gz").read_bytes()))
assert len(rows) == 57
idx = {(row["id"], row["seed"], row["mode"]): row for row in rows}
assert len(idx) == len(rows)
assert all(0 <= row["solver"]["nodes_expanded"] <= row["node_cap"] for row in rows)
for row in rows:
    assert bool(row.get("verified_root_frame1_solution")) == bool(
        row["solver"]["solved"]
    )
plain = idx["fresh", 2, 0]
observer = idx["fresh", 2, 1]
assert plain["best"] == observer["best"]
pairs = []
for seed in range(2, 10):
    pair = [idx["fresh", seed, mode] for mode in (1, 2)]
    record = {"seed": seed}
    for mode, row in zip(("observe", "prune"), pair):
        record[mode] = {
            "expanded": row["solver"]["nodes_expanded"],
            "pocket_hits": int(row["counts"][0]),
            "boxes_on_goals": row["best"]["on"],
            "best_three_box_dead": row["best"]["audit"]["dead"],
            "solution": row["solver"]["solved"],
        }
    record["same_best_path"] = pair[0]["best"]["actions"] == pair[1]["best"]["actions"]
    pairs.append(record)

out = dict(fresh_pairs=pairs)
for mode in ("observe", "prune"):
    out[mode] = dict(
        samples=len(pairs),
        expanded=sum(r[mode]["expanded"] for r in pairs),
        pocket_hits=sum(r[mode]["pocket_hits"] for r in pairs),
        median_pocket_hits=median(r[mode]["pocket_hits"] for r in pairs),
        best_on=[r[mode]["boxes_on_goals"] for r in pairs],
        solves=sum(r[mode]["solution"] for r in pairs),
    )
for kind in ("sibling", "predecessor"):
    cell = [r for r in rows if r["id"].startswith(kind)]
    assert len(cell) == 20
    out[kind] = dict(
        samples=len(cell),
        solves=sum(r["solver"]["solved"] for r in cell),
        expanded=sum(r["solver"]["nodes_expanded"] for r in cell),
        reached_node_cap=sum(
            r["solver"]["nodes_expanded"] == r["node_cap"] for r in cell
        ),
        reasons=dict(Counter(r["solver"]["reason"] for r in cell)),
        actual_expansions=[r["solver"]["nodes_expanded"] for r in cell],
    )
(folder / "native_summary.json").write_text(json.dumps(out, indent=2) + "\n")
