"""Registered, discovery-only availability screen for ADAM computational crossovers."""
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

# Locally use the tracked unmodified module, remotely it is staged byte-for-byte.
library = Path(__file__).resolve().parents[1] / "snapshot_optimizer_coast"
sys.path.insert(0, str(library))
import corridor as c

CONFIG = json.loads(Path("config.json").read_text())
SOURCES = json.loads(Path("sources.json").read_text())
KEYS = ("self", "near", "obs", "bias", "out")
NAMES = ("long1", "long2", "short")


def digest(values):
    return hashlib.sha256(b"".join(v.tobytes() for v in values)).hexdigest()


def board_hash(boards):
    payload = [dict(adj=b.adj, root=b.root, target=b.target, options=b.options) for b in boards]
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def score(params, boards, ticks):
    """Exact native two-junction probabilities and verified greedy paths."""
    out = []
    for lo in range(0, len(boards), 32):
        subset = boards[lo:lo+32]
        n = len(subset)
        rows = np.arange(n)
        nb, mask, x = c.pack(subset)
        pos = np.array([b.root for b in subset])
        probs, greedy = [], np.ones(n, dtype=bool)
        traces = [[] for _ in subset]
        for _ in range(2):
            cand = np.array([[p[0] for p in b.options[int(j)]] for b, j in zip(subset, pos)])
            correct = np.array([c.true_next(b, int(j)) for b, j in zip(subset, pos)])
            pr, *_ = c.forward(params, nb, mask, x, pos, cand, np.full(n, ticks),
                               ticks, np.random.default_rng(0), cache=False)
            probs.append(pr[rows, correct].astype(np.float64))
            greedy &= pr.argmax(axis=1) == correct
            paths = [b.options[int(j)][a] for b, j, a in zip(subset, pos, correct)]
            for trace, path in zip(traces, paths):
                trace.extend(path)
            pos = np.array([p[-1] for p in paths])
        assert all(c.explicit_replay(b, tr) for b, tr in zip(subset, traces))
        out.append(np.stack([*probs, probs[0]*probs[1], greedy], axis=1))
    vals = np.concatenate(out)
    upstream = c.evaluate(params, boards, ticks)
    assert abs(vals[:, 2].mean() - upstream["exact_mean_success"]) < 1e-7
    assert abs(vals[:, 0].mean() - upstream["mean_first_correct"]) < 1e-7
    return vals


def train(params, moment, variance, seed, age):
    cfg = CONFIG
    rng = [np.random.default_rng(np.random.SeedSequence(
        [cfg["continuation_seed_prefix"], seed, age, s])) for s in range(3)]
    steps = []
    for step in range(1, cfg["future_steps"] + 1):
        boards = [c.make_board(rng[0]) for _ in range(cfg["train_batch"])]
        grad, counts = c.weighted_training_batch(params, boards, cfg["train_group"],
                                                   rng[1], rng[2], "fixed")
        norm = c.update(params, moment, variance, grad, age + step, cfg["lr"])
        counts.update(gradient_norm=norm, board_hash=board_hash(boards),
                      random_state_hash=hashlib.sha256(json.dumps(
                          [r.bit_generator.state for r in rng], sort_keys=True).encode()).hexdigest(),
                      parameter_hash=digest(params.values()))
        steps.append(counts)
    return steps


def record(trial):
    mode, seed, age = trial
    cfg = CONFIG
    name = f"{mode}-{seed}"
    path = Path(cfg["training_reference"]) / f"{name}.npz"
    source = SOURCES[name]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == source["array_sha256"]
    ix = (age-100)//25
    with np.load(path) as raw:
        p, m, v = [{k: raw[f"{tag}_{k}"][ix].copy() for k in KEYS} for tag in ("P", "m", "v")]
    assert digest(p.values()) == source["ages"][str(age)]["parameter_hash"]
    banks = [c.bank(b, cfg["n_per_long_bank"], 2, 4, 6) for b in cfg["long_banks"]]
    banks.append(c.bank(cfg["short_bank"], cfg["n_short"], 2, 1, 2))
    ticks = [cfg["long_ticks"], cfg["long_ticks"], cfg["train_tick"]]
    arrays, training, scores = {}, {}, {}
    for arm in ("source", "carry", "reset_m"):
        weights = {k: z.copy() for k, z in p.items()}
        if arm != "source":
            mom = {k: z.copy() if arm == "carry" else np.zeros_like(z) for k, z in m.items()}
            var = {k: z.copy() for k, z in v.items()}
            training[arm] = train(weights, mom, var, seed, age)
        scores[arm] = {}
        for bank, b, t in zip(NAMES, banks, ticks):
            rows = score(weights, b, t)
            arrays[f"{arm}_{bank}"] = rows
            scores[arm][bank] = rows.mean(axis=0).tolist()
    for a, b in zip(training["carry"], training["reset_m"]):
        assert a["board_hash"] == b["board_hash"] and a["random_state_hash"] == b["random_state_hash"]
    assert training["carry"][0]["gradient_norm"] == training["reset_m"][0]["gradient_norm"]
    ident = f"{name}-{age}"
    root = Path("raw") / ident
    np.savez_compressed(root.with_suffix(".npz"), **arrays)
    root.with_suffix(".json").write_text(json.dumps(training) + "\n")
    return dict(mode=mode, seed=seed, age=age, scores=scores,
                bank_hashes={n: board_hash(b) for n,b in zip(NAMES,banks)})


if __name__ == "__main__":
    cfg = CONFIG
    trials = [(m,s,a) for m in cfg["eligible_modes"] for s in cfg["development_seeds"] for a in cfg["ages"]]
    assert not set(cfg["development_seeds"]) & set(cfg["sealed_forecast_seeds"])
    Path("raw").mkdir()
    with ProcessPoolExecutor(max_workers=len(trials)) as pool:
        rows = list(pool.map(record,trials))
    Path("scores.json").write_text(json.dumps(rows,indent=2)+"\n")
