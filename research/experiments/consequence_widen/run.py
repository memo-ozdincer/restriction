"""Paired CEGIS extensions of supplied small sorting networks."""

import argparse
import ast
import gzip
import hashlib
import itertools
import json
import re
import sys
import time
from multiprocessing import get_context
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "open_sort_retime"))
from retime import Retime, counterexample


def catalog():
    archive = HERE / "panel.json"
    if archive.exists():
        return json.loads(archive.read_text())["panel"]
    url = "https://bertdobbelaere.github.io/sorting_networks.html"
    path = Path("/tmp/rrl-sort-frontiers-dec3.htm")
    page = path.read_bytes() if path.exists() else urlopen(url).read()
    rows = {}
    for m in re.finditer(rb'<tr id="N(\d+)L(\d+)D(\d+)"><td>(.*?)</p>', page, re.S):
        n, g, d = map(int, m.group(1, 2, 3))
        shape = m.group(4).split(b'<p class="mono">')[-1]
        layers = [
            ast.literal_eval(x.decode()) for x in re.findall(rb"\[\(.*?\)\]", shape)
        ]
        rows.setdefault(n, []).append((g, d, layers))
    panel = []
    for n in range(5, 16):
        old, od, core = min(rows[n])
        for g, d, _ in rows[n + 1]:
            if d >= od:
                panel.append(dict(n=n + 1, g=g, d=d, old=old, core=core))
    (HERE / "panel.json").write_text(
        json.dumps(dict(url=url, sha256=hashlib.sha256(page).hexdigest(), panel=panel))
    )
    return panel


def audit(n, net):
    mask = (1 << (1 << n)) - 1
    w = [
        ((1 << (1 << i)) - 1) * (mask // ((1 << (2 << i)) - 1)) << (1 << i)
        for i in range(n)
    ]
    for layer in net:
        assert len(set(i for pair in layer for i in pair)) == 2 * len(layer)
        for i, j in layer:
            w[i], w[j] = w[i] & w[j], w[i] | w[j]
    return all((a & ~b) == 0 for a, b in zip(w, w[1:]))


def run(job):
    row, rank, mode, limit = job
    n, g, d, old, core = [row[k] for k in ("n", "g", "d", "old", "core")]
    start = time.monotonic()
    cls = Retime
    if mode.endswith("_arbitrary"):
        from arbitrary import Arbitrary
        from functools import partial

        cls = partial(Arbitrary, one="one_arbitrary" in mode)
    s = cls(n, core + [[]] * (d - len(core)), rank, g - old)
    if mode.startswith("fixed"):
        # All gates that were simultaneous must stay simultaneous. Independent
        # layer variables choose arbitrary strictly increasing absolute times.
        frames = []
        offset = 0
        for ti, layer in enumerate(core):
            opts = {}
            for t in range(ti, ti + d - len(core) + 1):
                sel = s.pool.id()
                opts[t] = sel
                for when in s.when[offset : offset + len(layer)]:
                    if t in when:
                        s.s.add_clause([-sel, when[t]])
                    else:
                        s.s.add_clause([-sel])
                if frames:
                    for u, prev in frames[-1].items():
                        if u >= t:
                            s.s.add_clause([-prev, -sel])
            s.one(opts.values())
            frames.append(opts)
            offset += len(layer)
    raw = []
    net = None
    for iteration in range(48 if limit <= 10000 else 1000):
        status, candidate = s.solve(limit)
        if status is not True:
            result = "unsat" if status is False else "conflict_limit"
            break
        x = counterexample(n, candidate)
        if x is None:
            assert audit(n, candidate)
            result = "sorted"
            net = candidate
            break
        assert x not in raw
        raw.append(x)
        s.observe(x)
    else:
        result = "iteration_limit"
    stats = s.s.accum_stats()
    s.s.delete()
    return dict(
        n=n,
        g=g,
        d=d,
        rank=rank,
        mode=mode,
        result=result,
        witness=net,
        rows=raw,
        stats=stats,
        limit=limit,
        seconds=round(time.monotonic() - start, 4),
    )


def launch(jobs, path, workers):
    with get_context("fork").Pool(workers) as pool, gzip.open(path, "wt") as f:
        for row in pool.imap_unordered(run, jobs):
            f.write(json.dumps(row) + "\n")
            f.flush()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["frontier", "relaxed"], default="frontier")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    panel = catalog()
    if args.phase == "relaxed":
        with gzip.open(HERE / "frontier.jsonl.gz", "rt") as f:
            rows = [json.loads(l) for l in f]
        done = {(r["n"], r["g"], r["d"]) for r in rows if r["result"] == "sorted"}
        panel = [
            dict(p, d=p["d"] + 1) for p in panel if (p["n"], p["g"], p["d"]) not in done
        ][:8]
    launch(
        [
            (p, r, m, 5000)
            for p in panel
            for r in range(p["n"])
            for m in ("fixed", "retime")
        ],
        HERE / (args.phase + ".jsonl.gz"),
        args.workers,
    )
