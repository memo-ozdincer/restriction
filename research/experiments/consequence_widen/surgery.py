import gzip, itertools, json
from multiprocessing import get_context
from run import HERE, catalog, run


def search(job):
    p, remove, rank, mode = job
    pos = set(remove)
    index = 0
    core = []
    for layer in p["core"]:
        sub = []
        for edge in layer:
            if index not in pos:
                sub.append(edge)
            index += 1
        core.append(sub)
    r = run((dict(p, core=core, old=p["old"] - len(remove)), rank, mode, 5000))
    r["remove"] = remove
    return r


def jobs(n, g, d, k, targets):
    p = next(p for p in catalog() if p["n"] == n)
    return [
        (dict(p, g=g, d=d), rem, r, m)
        for rem in itertools.combinations(range(p["old"]), k)
        for r in range(n)
        for m in targets
    ]


def launch(batch, tag, workers=5):
    with get_context("fork").Pool(workers) as ex, gzip.open(
        HERE / f"{tag}.jsonl.gz", "wt"
    ) as f:
        for row in ex.imap_unordered(search, batch, chunksize=3):
            f.write(json.dumps(row) + "\n")
            f.flush()


if __name__ == "__main__":
    for n, g, d, k in [(10, 29, 8, 1), (10, 30, 8, 1), (12, 39, 9, 1)]:
        launch(jobs(n, g, d, k, ["fixed", "retime"]), f"surgery{n}-{g}-{k}")
