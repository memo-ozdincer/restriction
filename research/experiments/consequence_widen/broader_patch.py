from run import HERE, catalog, launch

if __name__ == "__main__":
    tasks = []
    for n, limits, d in [(10, [29, 30, 31], 8), (12, [39, 40], 9)]:
        p = next(p for p in catalog() if p["n"] == n)
        for g in limits:
            tasks.extend(
                (dict(p, g=g, d=d), r, m, 10000)
                for r in range(n)
                for m in ("fixed_arbitrary", "retime_arbitrary")
            )
    launch(tasks, HERE / "arbitrary.jsonl.gz", 4)
