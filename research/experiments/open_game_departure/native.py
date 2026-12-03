import concurrent.futures
import gzip
import json
import re
import subprocess
import tempfile
import time
from pathlib import Path

from trace import audit, dirs, folder, moves, path, plus, render, source

base = Path("/tmp/beear115-go")


def walking(f, b, p, dest):
    parents = {p: None}
    queue = [p]
    for n in queue:
        if n == dest:
            break
        for i, d in enumerate(dirs):
            v = plus(n, d)
            if v in f and v not in b and v not in parents:
                parents[v] = (n, "urdl"[i])
                queue.append(v)
    out = ""
    while p != dest:
        dest, c = parents[dest]
        out = c + out
    return out


def replay(f, b, p, actions):
    n = 0
    for c in actions:
        u = plus(p, dirs["urdl".index(c.lower())])
        assert u in f and (u in b) == c.isupper()
        if c.isupper():
            v = plus(u, dirs["URDL".index(c)])
            assert v in f and v not in b
            b = (b - {u}) | {v}
            n += 1
        p = u
    return b, p, n


def run(args):
    ident, seed, mode, limit, board, origin, prefix = args
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        f, b, g, p = board
        inp = tmp / "state.xsb"
        inp.write_text(render(f, b, g, p))
        exe = base / ("soksolv" if mode == 0 else "soksolv-pocket")
        cmd = [
            str(exe),
            "-strategy",
            "macro",
            "-nodes",
            str(limit),
            "-t",
            "60",
            "-mem",
            "1536",
            "-procs",
            "1",
            "-seed",
            str(seed),
            "-best-dump",
            str(tmp),
        ]
        if mode:
            cmd += ["-open-pocket", str(mode)]
        now = time.monotonic()
        proc = subprocess.run(
            cmd + [str(inp), "1"], capture_output=True, text=True, timeout=90
        )
        result = json.loads(proc.stdout)
        seconds = time.monotonic() - now
        counts = re.findall(r"pocket-observations (\d+)", proc.stderr)
        row = dict(
            id=ident,
            seed=seed,
            mode=mode,
            node_cap=limit,
            seconds=seconds,
            returncode=proc.returncode,
            counts=counts,
            solver=result,
            stderr=proc.stderr,
            entry_prefix=prefix,
        )
        sr = result.get("solution", "")
        if result["solved"]:
            bb, _, n = replay(f, b, p, sr)
            assert bb == g and n == result["pushes"]
            o, _, n = replay(*origin, prefix + sr)
            assert o == g
            row["verified_root_frame1_solution"] = prefix + sr
        files = list(tmp.glob("*.path"))
        for loc in files:
            act = loc.read_text().strip()
            bb, pp, n = replay(f, b, p, act)
            o, op, _ = replay(*origin, prefix + act)
            assert (o, op) == (bb, pp)
            row["best"] = dict(
                actions=act,
                on=len(bb & g),
                pushes=n,
                info=loc.with_suffix(".info").read_text(),
                audit=audit(f, bb, g, pp, tmp / "projection.xsb"),
            )
        return row


def record(job):
    key = "-".join(map(str, job[:3]))
    directory = base / "records"
    directory.mkdir(exist_ok=True)
    filename = directory / (key + ".json")
    if filename.exists():
        return json.loads(filename.read_text())
    row = run(job)
    filename.write_text(json.dumps(row))
    return row


def main():
    f, g, trajectory = path()
    origin = (f, trajectory[0][3], trajectory[0][4])
    prefix = (source / "snapshot/restricted/prefix.txt").read_text().strip()
    old = json.loads((folder / "trace.json").read_text())
    n = old["first"]
    step, tick, _, b, p = trajectory[n - 1]
    jobs = []
    for seed in range(2, 10):
        for mode in [1, 2] + ([0] if seed == 2 else []):
            jobs.append(
                ("fresh", seed, mode, 100000, (f, origin[1], g, origin[2]), origin, "")
            )
    auditrows = {
        (tuple(r["action"]["box"]), r["action"]["dir"]): r for r in old["siblings"]
    }
    index = 0
    for a, bb, pp in moves(f, b, p):
        r = auditrows[(a["box"], a["dir"])]
        if r["dead"]:
            continue
        index += 1
        vec = dirs["URDL".index(a["dir"])]
        behind = (a["box"][0] - vec[0], a["box"][1] - vec[1])
        path_a = prefix[:tick] + walking(f, b, p, behind) + a["dir"]
        assert replay(*origin, path_a)[:2] == (bb, pp)
        seed = 100 + index
        jobs.extend(
            [
                (f"sibling-{index}", seed, 0, 25000, (f, bb, g, pp), origin, path_a),
                ("predecessor", seed, 0, 25000, (f, b, g, p), origin, prefix[:tick]),
            ]
        )
    out = []
    with concurrent.futures.ThreadPoolExecutor(4) as e:
        for row in e.map(record, jobs):
            out.append(row)
            print(
                row["id"],
                row["seed"],
                row["mode"],
                row["solver"]["solved"],
                row["counts"],
                flush=True,
            )
    with gzip.GzipFile(folder / "native.json.gz", "wb", mtime=0) as outp:
        outp.write(json.dumps(out).encode())


if __name__ == "__main__":
    main()
