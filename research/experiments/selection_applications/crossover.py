"""Pair the missing-control certificate with the archived lazy selection protocol."""
import gzip
import json
from pathlib import Path

import numpy as np

import lazy

ROOT = Path(__file__).resolve().parent
BASIS = tuple(1 << i for i in range(8))


def directional(matrix):
    rows = np.packbits(matrix, axis=1, bitorder="little").flatten().tolist()
    deltas = [end ^ start for end, start in zip(rows, BASIS) if end != start]
    missing = set(deltas).difference(BASIS, rows)
    return len(deltas) + (len(missing) + 1) // 2


def missing_control(matrix):
    return max(directional(matrix), directional(matrix.T))


def archive():
    results = []
    previous = json.loads((ROOT / "lazy_audit.json").read_text())
    for stem in ("fixed", "dynamic", "fixed-64", "dynamic-64"):
        for row in json.load(gzip.open(ROOT / (stem + ".json.gz"))):
            tasks = lazy.prepare(np.array(row["x"], np.uint8), stem.split("-")[0])
            bank = row["arms"]["alpha"]
            scores = [len(c["raw"]) if "raw" in c else None for c in bank["candidates"]]
            upgraded = []
            for old, idx, l, mid, r, *others in tasks:
                bound = len(l) + len(r) + missing_control(mid)
                assert old <= bound
                assert scores[idx] is None or bound <= scores[idx]
                upgraded.append((bound, idx, l, mid, r, *others))
            rec = dict(name=row["name"], stem=stem, width=row["n"], kind=row["kind"])
            for label, group in [("changed", tasks), ("missing", upgraded)]:
                picked, used = lazy.certified(scores, group)
                assert picked == bank["ids"]["top8of50"]
                calls = sum(bank["candidates"][i]["calls"] for i in used)
                rec[label] = dict(used=used, calls=calls, picked=picked)
            prev = previous[len(results)]
            assert (prev["file"], prev["name"], prev["results"]["1"]["used"]) == (stem, row["name"], rec["changed"]["used"])
            results.append(rec)
    return results


def live_pair():
    import tempfile
    rows = []
    baseline = json.load(gzip.open(ROOT / "lazy_live.json.gz"))
    original_dir, original_bound = lazy.HERE, lazy.lower
    try:
        for label, function in [("changed", original_bound), ("missing", missing_control)]:
            with tempfile.TemporaryDirectory() as temp:
                lazy.HERE, lazy.lower = Path(temp), function
                lazy.live()
                result = json.load(gzip.open(Path(temp) / "lazy_live.json.gz"))
            for i,(old, new) in enumerate(zip(baseline, result, strict=True)):
                assert old["name"] == new["name"] and old["x"] == new["x"]
                for arm in new["trials"]:
                    assert arm["circuits"] == old["trials"][0]["circuits"]
                    assert arm["picks"] == old["trials"][0]["picks"]
                if label == "changed":
                    rows.append(dict(name=old["name"]))
                rows[i][label] = new["trials"]
    finally:
        lazy.HERE, lazy.lower = original_dir, original_bound
    return rows


if __name__ == "__main__":
    records = dict(archive=archive(), live=live_pair())
    with gzip.GzipFile(ROOT / "crossover.json.gz", "wb", mtime=0) as f:
        f.write(json.dumps(records, separators=(",", ":")).encode())
