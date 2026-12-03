import gzip
import json
import random
from multiprocessing import get_context
from run import HERE, catalog, run
from retime import events


def draw(n, d, core, rng, rule):
    iv = events(n - 1, core + [[]] * (d - len(core)))
    layers = [[] for _ in range(d)]
    times = []
    for e in iv:
        lo = max((times[p] + 1 for p in e["pred"]), default=0)
        hi = e["late"]
        t = lo if rule == "early" else hi if rule == "late" else rng.randint(lo, hi)
        times.append(t)
        layers[t].append(e["edge"])
    assert all(len(set(i for pair in L for i in pair)) == 2 * len(L) for L in layers)
    return layers


def solve(batch):
    p, core, mode = batch
    rows = []
    for rank in range(p["n"]):
        row = run((dict(p, core=core), rank, mode, 5000))
        rows.append(row)
        if row["result"] == "sorted":
            break
    return rows


if __name__ == "__main__":
    output = []
    for n, g, d in [(10, 31, 8), (12, 40, 9)]:
        p = next(p for p in catalog() if p["n"] == n)
        p.update(g=g, d=d)
        rng = random.Random(20261203)
        ids = {}
        seq = []
        tasks = []
        for rule in ["early", "late"] + ["random"] * 64:
            layout = draw(n, d, p["core"], rng, rule)
            key = json.dumps(layout)
            if key not in ids:
                ids[key] = len(tasks)
                tasks.append((p, layout, "fixed"))
            seq.append(ids[key])
        with get_context("fork").Pool(4) as ex:
            rows = list(ex.map(solve, tasks))
        solo = solve((p, p["core"], "retime"))
        output.append(
            dict(
                n=n,
                sample_indices=seq,
                layouts=[t[1] for t in tasks],
                results=rows,
                joint=solo,
            )
        )
        with gzip.open(HERE / "random_control.json.gz", "wt") as f:
            json.dump(output, f)
