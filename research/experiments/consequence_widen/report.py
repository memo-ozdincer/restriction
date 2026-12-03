"""Replay published experiment witnesses and report comparisons from saved data."""

import gzip
import json
from collections import Counter
from run import HERE, audit
from consequences import batcher


def read(f):
    with gzip.open(f, "rt") as stream:
        return [json.loads(line) for line in stream]


def status(rows):
    return dict(Counter(r["result"] for r in rows))


def milestones():
    out = {}
    distinct = {}
    total = 0
    for path in sorted(HERE.glob("*.jsonl.gz")):
        rows = read(path)
        winners = [r for r in rows if r["result"] == "sorted"]
        for row in winners:
            net = row["witness"]
            n = row["n"]
            assert sum(map(len, net)) <= row["g"] and len(net) == row["d"]
            key = json.dumps([n, [sorted(l) for l in net]])
            if key not in distinct:
                distinct[key] = audit(n, net)
            assert distinct[key]
            total += 1
        out[path.name] = dict(
            rows=len(rows),
            result=status(rows),
            seconds=sum(r["seconds"] for r in rows),
            winning_tasks=sorted(
                set((r["n"], r["g"], r["d"], r["mode"]) for r in winners)
            ),
        )
    random = []
    for entry in json.load(gzip.open(HERE / "random_control.json.gz", "rt")):
        table = entry["results"]
        order = entry["sample_indices"]
        sample = order[2:]
        hit = lambda i: table[i][-1]["result"] == "sorted"
        seen = set()
        searches = 0
        sec = 0
        for j, i in enumerate(sample):
            if i not in seen:
                seen.add(i)
                searches += len(table[i])
                sec += sum(x["seconds"] for x in table[i])
            if hit(i):
                break
        for rr in [*table, entry["joint"]]:
            for r in rr:
                if r["result"] == "sorted":
                    assert audit(r["n"], r["witness"])
        random.append(
            dict(
                n=entry["n"],
                unique=len(set(sample)),
                hits=sum(map(hit, sample)),
                first_sample=j + 1,
                searches=searches,
                seconds=sec,
                joint_seconds=sum(x["seconds"] for x in entry["joint"]),
                baseline=[hit(i) for i in order[:2]],
            )
        )
    control = {}
    for n in [9, 10, 11, 12]:
        b = batcher(n)
        assert audit(n, b)
        control[n] = dict(gates=sum(map(len, b)), depth=len(b))
    summary = dict(
        panels=out,
        positive_rows=total,
        distinct_checked=len(distinct),
        random=random,
        batcher=control,
    )
    (HERE / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    milestones()
