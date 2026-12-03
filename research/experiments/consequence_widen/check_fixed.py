import gzip, itertools, json, sys
from run import HERE, catalog, counterexample, audit

sys.path.insert(0, str(HERE.parent / "open_sort_departure"))
from augment import Patch


def check(r, core, star):
    ret = []
    for times in itertools.combinations(range(r["d"]), len(core)):
        schedule = [[] for _ in range(r["d"])]
        for i, t in enumerate(times):
            schedule[t] = core[i]
        p = Patch(schedule, r["n"], r["rank"], r["g"] - sum(map(len, core)))
        if star:
            for _, opts, _ in p.layers:
                for e, v in opts.items():
                    if r["rank"] not in e:
                        p.s.add_clause([-v])
        for x in r["rows"]:
            p.example(x)
        extra = []
        while True:
            ok, net = p.proposal(50000)
            if ok is not True:
                break
            x = counterexample(r["n"], net)
            if x is None:
                assert audit(r["n"], net)
                break
            extra.append(x)
            p.example(x)
        ret.append(
            dict(
                times=times,
                status="unsat" if ok is False else "cap" if ok is None else "sorted",
                more=extra,
            )
        )
        p.s.delete()
    return ret


if __name__ == "__main__":
    o = []
    for n, g, star, fname in [
        (10, 33, True, "boundary10"),
        (12, 40, True, "boundary12"),
        (10, 29, False, "arbitrary"),
        (12, 39, False, "arbitrary"),
        (10, 30, False, "arbitrary"),
        (12, 40, False, "arbitrary"),
    ]:
        p = next(p for p in catalog() if p["n"] == n)
        rows = [json.loads(l) for l in gzip.open(HERE / (fname + ".jsonl.gz"), "rt")]
        r = next(
            r
            for r in rows
            if r["n"] == n
            and r["g"] == g
            and r["rank"] == 0
            and r["mode"].startswith("fixed")
        )
        checks = check(r, p["core"], star)
        assert (
            all(c["status"] == "unsat" for c in checks)
            if r["result"] == "unsat"
            else any(c["status"] == "sorted" for c in checks)
        )
        o.append(dict(n=n, g=g, star=star, rank=0, rows=checks))
    (HERE / "fixed_audit.json").write_text(json.dumps(o, indent=1))
