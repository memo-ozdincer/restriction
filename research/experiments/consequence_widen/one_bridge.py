from run import HERE, catalog, launch

if __name__ == "__main__":
    launch(
        [
            (p, r, m, 5000)
            for p in catalog()
            for r in range(p["n"])
            for m in ("fixed_one_arbitrary", "fixed_arbitrary")
        ],
        HERE / "bridge.jsonl.gz",
        3,
    )
