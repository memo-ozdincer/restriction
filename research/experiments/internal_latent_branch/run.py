"""Terminal-only two-workspace graph puzzle. Pure NumPy, manual policy gradients."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import time

import numpy as np

MODES = ("serial", "random", "learned", "learned-switch")
ROUTE_SRC = np.array([0, 1, 0, 1])
ROUTE_DST = np.array([0, 1, 1, 0])


def make_graphs(rng, count, lo, hi, nodes):
    """Two independently drawn chains, randomized labels and random goal branch."""
    assert nodes >= 2 * (hi + 1)
    succ = np.full((count, nodes), -1, np.int32)
    pred = np.full_like(succ, -1)
    features = np.zeros((count, nodes, 4), np.float32)
    starts = np.empty((count, 2), np.int32)
    correct = rng.integers(2, size=count)
    lengths = rng.integers(lo, hi + 1, size=(count, 2))
    for b in range(count):
        order = rng.permutation(nodes)
        pos = 0
        for j in range(2):
            n = lengths[b, j] + 1
            chain = order[pos:pos+n]
            pos += n
            starts[b, j] = chain[0]
            features[b, chain[0], j] = 1
            features[b, chain[-1], 2 + int(j != correct[b])] = 1
            succ[b, chain[:-1]] = chain[1:]
            pred[b, chain[1:]] = chain[:-1]
        unused = order[pos:]
        succ[b, unused] = unused
        pred[b, unused] = unused
    return dict(succ=succ, pred=pred, features=features, starts=starts,
                lengths=lengths, correct=correct)


def repeat_graphs(graph, group_size):
    return {k: np.repeat(v, group_size, axis=0) for k, v in graph.items()}


def graph_hash(graph):
    digest = hashlib.sha256()
    for k in sorted(graph):
        digest.update(k.encode())
        digest.update(np.ascontiguousarray(graph[k]).tobytes())
    return digest.hexdigest()


def verify(graph, choice):
    """Native successor walk, no distances or generated correct-choice label used."""
    b = np.arange(len(choice))
    state = graph["starts"][b, choice].copy()
    succ = graph["succ"]
    hit = np.zeros(len(choice), dtype=bool)
    for _ in range(succ.shape[1]):
        hit |= (state >= 0) & (graph["features"][b, state.clip(0), 2] == 1)
        state = np.where(state >= 0, succ[b, state.clip(0)], -1)
    return hit


def verify_scalar(graph, choices):
    """Independent exhaustive audit for final evaluation; handles cycles."""
    results = []
    for i, action in enumerate(choices):
        u = int(graph["starts"][i, action])
        seen = set()
        while u != -1 and u not in seen:
            if graph["features"][i, u, 2]:
                break
            seen.add(u)
            u = int(graph["succ"][i, u])
        results.append(u != -1 and bool(graph["features"][i, u, 2]))
    return np.asarray(results, bool)


def params(rng, width):
    def w(a, b):
        return rng.normal(0, 0.45 / np.sqrt(a), (a, b)).astype(np.float32)
    return dict(x=w(4, width), h=w(width, width), s=w(width, width),
                p=w(width, width), b=np.zeros(width, np.float32),
                out=w(width, 2), route=w(2 * width, 4),
                rb=np.zeros(4, np.float32))


def gather(state, index):
    result = state[np.arange(len(state))[:, None], index.clip(0)]
    return result * (index[..., None] >= 0)


def softmax(logits):
    p = np.exp(logits - logits.max(axis=1, keepdims=True))
    return p / p.sum(axis=1, keepdims=True)


def sample(p, u):
    return np.minimum((u[:, None] >= p.cumsum(axis=1)).sum(axis=1), p.shape[1]-1)


def flat_dot(a, b):
    return a.reshape(-1, a.shape[-1]).T @ b.reshape(-1, b.shape[-1])


def compute(graph, weights, ticks, mode, route_u, output_u, greedy=False, fixed=None, noise=None):
    x = graph["features"]
    succ, pred = graph["succ"], graph["pred"]
    batch, nodes = x.shape[:2]
    width = weights["h"].shape[0]
    b = np.arange(batch)
    states = np.zeros((batch, 2, nodes, width), np.float32)
    xembed = x @ weights["x"] + weights["b"]
    records = []
    route_counts = np.zeros(4, np.int64)
    for t in range(ticks):
        means = states.mean(axis=2).reshape(batch, -1)
        rp = softmax(means @ weights["route"] + weights["rb"])
        if fixed is not None:
            operation = fixed[t]
        elif mode == "serial":
            operation = np.zeros(batch, np.int64)
        elif mode == "random":
            operation = np.minimum((route_u[t] * 4).astype(np.int64), 3)
        else:
            operation = sample(rp, route_u[t])
        route_counts += np.bincount(operation, minlength=4)
        src, dst = ROUTE_SRC[operation], ROUTE_DST[operation]
        h = states[b, src]
        hs, hp = gather(h, succ), gather(h, pred)
        z = xembed + h @ weights["h"] + hs @ weights["s"] + hp @ weights["p"]
        if noise is not None:
            z += noise[t]
        new = np.tanh(z)
        # One and only one recurrent update; copy is represented by src!=dst.
        states[b, dst] = new
        records.append((means, rp, operation, src, dst, h, hs, hp, new))
    combined = states.sum(axis=1)
    candidates = combined.sum(axis=1) / np.sqrt(nodes).astype(np.float32)
    logits = candidates @ weights["out"]
    p = softmax(logits)
    choices = p.argmax(axis=1) if greedy else sample(p, output_u)
    reward = verify(graph, choices)
    return dict(reward=reward, choices=choices, p=p, records=records, candidates=candidates,
                states=states, counts=route_counts,
                diversity=float(np.sqrt(np.mean((states[:, 0]-states[:, 1])**2))))


def gradient(graph, w, trace, advantage, mode):
    """Negative reward-weighted log-likelihood gradients, through all updates."""
    x, succ, pred = graph["features"], graph["succ"], graph["pred"]
    batch, nodes = x.shape[:2]
    b = np.arange(batch)
    grad = {k: np.zeros_like(v) for k, v in w.items()}
    dlogits = trace["p"].copy()
    dlogits[b, trace["choices"]] -= 1
    dlogits *= advantage[:, None] / batch
    grad["out"] = trace["candidates"].T @ dlogits
    dx = np.broadcast_to((dlogits @ w["out"].T)[:, None] / np.sqrt(nodes).astype(np.float32),
                         trace["states"][:, 0].shape)
    ds = np.repeat(dx[:, None], 2, axis=1)
    d_xembed = np.zeros_like(dx)
    for means, rp, action, src, dst, h, hs, hp, new in trace["records"][::-1]:
        dz = ds[b, dst] * (1 - new**2)
        ds[b, dst] = 0
        grad["h"] += flat_dot(h, dz)
        grad["s"] += flat_dot(hs, dz)
        grad["p"] += flat_dot(hp, dz)
        d_xembed += dz
        # Succ and pred are mutual inverses on nonterminal edges.
        ds[b, src] += dz @ w["h"].T + gather(dz @ w["s"].T, pred) + gather(dz @ w["p"].T, succ)
        if mode == "learned":
            dq = rp.copy()
            dq[b, action] -= 1
            dq *= advantage[:, None] / batch
            grad["route"] += means.T @ dq
            grad["rb"] += dq.sum(axis=0)
            ds += (dq @ w["route"].T).reshape(batch, 2, 1, -1) / nodes
    grad["x"] = flat_dot(x, d_xembed)
    grad["b"] = d_xembed.sum(axis=(0, 1))
    return grad


def adam(w, grad, m, v, step, lr):
    norm = np.sqrt(sum(float((g * g).sum()) for g in grad.values()))
    scale = min(1., 5. / max(norm, 1e-12))
    for k in w:
        g = grad[k] * scale
        m[k] *= .9
        m[k] += .1 * g
        v[k] *= .999
        v[k] += .001 * g*g
        w[k] -= lr * (m[k] / (1 - .9**step)) / (np.sqrt(v[k] / (1 - .999**step)) + 1e-8)
    return float(norm)


def arm(mode, step, updates):
    return ("learned" if step < int(.6 * updates) else "serial") if mode == "learned-switch" else mode


def evaluate(w, mode, ticks, seed, n, sigma=0.):
    panel = {}
    for lo, hi, nodes in [(1,3,14), (4,5,18), (6,7,22)]:
        graph = make_graphs(np.random.default_rng(seed + lo), n, lo, hi, nodes)
        rng = np.random.default_rng(seed + lo + 123)
        route_u, output_u = rng.random((ticks, n)), np.random.default_rng(seed + lo + 456).random(n)
        noise = make_noise(np.random.default_rng(seed + lo + 789), ticks, n, nodes,
                           w["h"].shape[0], sigma)
        tr = compute(graph, w, ticks, mode, route_u, output_u, noise=noise)
        audit = verify_scalar(graph, tr["choices"])
        assert np.array_equal(tr["reward"], audit)
        assert np.array_equal(audit, tr["choices"] == graph["correct"])
        # Greedy readout on the same routed internal states, not extra policy search.
        greedy_choice = tr["p"].argmax(axis=1)
        greedy = verify_scalar(graph, greedy_choice)
        panel[f"{lo}-{hi}"] = dict(hits=int(audit.sum()), greedy_hits=int(greedy.sum()),
            n=n, graph_hash=graph_hash(graph), route_counts=tr["counts"].tolist(),
            diversity=tr["diversity"])
    return panel


def make_noise(rng, ticks, n, nodes, width, sigma):
    if sigma == 0:
        return None
    return rng.standard_normal((ticks, n, nodes, width), dtype=np.float32) * np.float32(sigma)


def parameter_hash(w):
    return hashlib.sha256(b"".join(w[k].tobytes() for k in sorted(w))).hexdigest()


def snapshot_eval(w, native, args):
    evaluation = {}
    for mode in sorted(set((native, "serial"))):
        for ticks in (args.ticks, args.ticks * 2):
            evaluation[f"{mode}-{ticks}"] = evaluate(w,mode,ticks,args.seed+90000,args.eval_n)
            if args.sigma:
                evaluation[f"{mode}-{ticks}-noise"] = evaluate(w,mode,ticks,args.seed+90000,args.eval_n,args.sigma)
    return evaluation


def main(args):
    started = time.monotonic()
    w = params(np.random.default_rng(args.seed), args.width)
    init_hash = parameter_hash(w)
    m = {k: np.zeros_like(v) for k,v in w.items()}
    v = {k: np.zeros_like(v) for k,v in w.items()}
    task_rng = np.random.default_rng(args.seed+10000)
    route_rng = np.random.default_rng(args.seed+20000)
    out_rng = np.random.default_rng(args.seed+30000)
    noise_rng = np.random.default_rng(args.seed+40000)
    noise_digest = hashlib.sha256()
    pre_switch = None
    scores = []
    routes = np.zeros(4, np.int64)
    total_hits = 0
    task_digest = hashlib.sha256()
    n = args.groups * args.group_size
    for t in range(args.updates):
        raw = make_graphs(task_rng, args.groups, 1,3,14)
        task_digest.update(graph_hash(raw).encode())
        graph = repeat_graphs(raw, args.group_size)
        active = arm(args.mode, t, args.updates)
        noise = make_noise(noise_rng, args.ticks, n, 14, args.width, args.sigma)
        if noise is not None:
            noise_digest.update(noise.tobytes())
        tr = compute(graph, w, args.ticks, active, route_rng.random((args.ticks,n)),out_rng.random(n),noise=noise)
        rewards = tr["reward"].astype(np.float32)
        rr = rewards.reshape(args.groups,args.group_size)
        advantage = (rr - rr.mean(axis=1,keepdims=True)).reshape(-1)
        grad = gradient(graph,w,tr,advantage,active)
        # Router is not trained in serial or random arms; remove momentum after switching.
        if active != "learned":
            m["route"].fill(0); m["rb"].fill(0)
            v["route"].fill(0); v["rb"].fill(0)
        gnorm = adam(w,grad,m,v,t+1,args.lr)
        total_hits += int(rewards.sum())
        routes += tr["counts"]
        if t == 0 or (t+1) % max(1,args.updates//10) == 0 or t+1 == args.updates:
            scores.append(dict(update=t+1, hits_so_far=total_hits, latest_hits=int(rewards.sum()),
                               mixed_groups=int(((rr.sum(1)>0)&(rr.sum(1)<args.group_size)).sum()),
                               gnorm=gnorm, route_counts=routes.tolist(), phase=active))
        if t+1 == max(1, int(.6*args.updates)):
            pre_switch = dict(update=t+1, parameter_sha256=parameter_hash(w),
                              optimizer_sha256=parameter_hash(m)+parameter_hash(v),
                              task_sha256=task_digest.hexdigest(),
                              noise_sha256=noise_digest.hexdigest(),
                              evaluation=snapshot_eval(w,active,args))
    native = arm(args.mode,args.updates-1,args.updates)
    evaluation = snapshot_eval(w,native,args)
    report = dict(config=vars(args), init_sha256=init_hash, training_graph_sha256=task_digest.hexdigest(),
                  parameter_count=int(sum(z.size for z in w.values())),
                  training_episodes=n*args.updates, recurrent_ticks=n*args.updates*args.ticks,
                  router_calls=n*args.updates*args.ticks, total_hits=total_hits,
                  training_noise_sha256=noise_digest.hexdigest(), pre_switch=pre_switch,
                  training_records=scores, final_evaluation=evaluation,
                  weights={k:z.tolist() for k,z in w.items()},
                  platform=platform.platform(), numpy=np.__version__, seconds=time.monotonic()-started)
    Path(args.output).parent.mkdir(parents=True,exist_ok=True)
    Path(args.output).write_text(json.dumps(report, indent=2)+"\n")
    print(args.mode,args.seed, "seconds",round(report["seconds"],2),
          {k:{s:r["hits"] for s,r in v.items()} for k,v in evaluation.items()},flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=MODES, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--updates",type=int,default=1600)
    parser.add_argument("--width",type=int,default=16)
    parser.add_argument("--ticks",type=int,default=4)
    parser.add_argument("--groups",type=int,default=24)
    parser.add_argument("--group-size",type=int,default=8)
    parser.add_argument("--eval-n",type=int,default=2048)
    parser.add_argument("--lr",type=float,default=.004)
    parser.add_argument("--sigma",type=float,default=.05)
    parser.add_argument("--output",required=True)
    main(parser.parse_args())
