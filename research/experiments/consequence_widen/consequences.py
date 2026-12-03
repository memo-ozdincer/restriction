from run import HERE, catalog, launch
from retime import events


def schedule(core, field):
    layers = [[] for _ in core]
    for e in events(max(max(p) for l in core for p in l) + 1, core):
        layers[e[field]].append(e["edge"])
    return layers


def batcher(n):
    width = 1 << (n - 1).bit_length()
    seq = []

    def merge(low, size, step):
        stride = step * 2
        if stride < size:
            merge(low, size, stride)
            merge(low + step, size, stride)
            seq.extend(
                (i, i + step) for i in range(low + step, low + size - step, stride)
            )
        else:
            seq.append((low, low + step))

    def build(low, size):
        if size > 1:
            h = size // 2
            build(low, h)
            build(low + h, h)
            merge(low, size, 1)

    build(0, width)
    use = [p for p in seq if p[1] < n]
    layers = []
    last = [-1] * n
    for a, b in use:
        t = 1 + max(last[a], last[b])
        if t == len(layers):
            layers.append([])
        layers[t].append((a, b))
        last[a] = last[b] = t
    return layers


if __name__ == "__main__":
    panel = catalog()
    tasks = []
    for p in panel:
        if p["n"] >= 7 and p["d"] == len(p["core"]):
            tasks.extend(
                (dict(p, g=p["g"] + 1), r, m, 5000)
                for r in range(p["n"])
                for m in ("fixed", "retime")
            )
    launch(tasks, HERE / "one_extra.jsonl.gz", 4)
    # Denser grids to locate minimum; strong exact checks follow only where relevant.
    for n, g, d in [(10, 31, 8), (12, 40, 9)]:
        p = next(p for p in panel if p["n"] == n and p["g"] == g)
        tasks = [
            (dict(p, g=k, d=d), r, m, 20000)
            for k in range(g - 1, p["old"] + d + 1)
            for r in range(n)
            for m in ("fixed", "retime")
        ]
        launch(tasks, HERE / f"boundary{n}.jsonl.gz", 4)
        for sched in ["early", "late", "batcher"]:
            core = batcher(n - 1) if sched == "batcher" else schedule(p["core"], sched)
            old = sum(map(len, core))
            if len(core) > d or g < old:
                continue
            tasks = [
                (dict(p, core=core, old=old, g=g, d=d), r, m, 20000)
                for m in (("retime", "fixed") if sched == "batcher" else ("fixed",))
                for r in range(n)
            ]
            launch(tasks, HERE / f"control{n}-{sched}.jsonl.gz", 4)
