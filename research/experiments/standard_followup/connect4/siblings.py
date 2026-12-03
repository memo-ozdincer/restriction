"""Exact labels for legal alternative replies on siblings of public game positions."""
from pathlib import Path
import hashlib
import itertools
import json
import os
import platform
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "standard_discovery_20261203" / "connect4"
sys.path.insert(0, str(BASE))
from mcts_check import ONNX, SOURCE, legal, mcts, mv, parse, play, search, win


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    started = time.time()
    dataset = BASE / "Test_L2_R1.txt"
    model = SOURCE / "web/models/large.onnx"
    parents = [line.split()[0] for line in dataset.read_text().splitlines()]
    parents = [s for s in parents if len(s) >= 22]
    queries = {}
    for s in parents:
        board = parse(s)
        for c in legal(board[1]):
            child, terminal = play(*board, c)
            if terminal or any(win(child[0] | mv(child[1], a)) for a in legal(child[1])):
                continue
            queries[s + str(c+1)] = child
    solver = Path(os.environ["PONS_SOLVER"])
    raw = subprocess.run([solver, "-a"], input="\n".join(queries)+"\n", text=True,
                         capture_output=True, check=True).stdout
    scores = {}
    for line in raw.splitlines():
        seq, *labels = line.split()
        scores[seq] = list(map(int, labels))
    assert set(queries) == set(scores)
    unique = {}
    for s, b in queries.items():
        winning = [c+1 for c in legal(b[1]) if scores[s][c] > 0]
        if len(winning) == 1:
            unique[s] = winning[0]
    pairs = []
    for s in parents:
        siblings = [s+str(i) for i in range(1,8) if s+str(i) in unique]
        pair = next((ab for ab in itertools.combinations(siblings,2)
                     if unique[ab[0]] != unique[ab[1]]), None)
        if pair:
            pairs.append(pair)
    print(len(parents), len(queries),len(unique),len(pairs),flush=True)
    net = ONNX(model, [])
    rows = []
    for pair in pairs:
        twins = []
        for s in pair:
            b = queries[s]
            prior = net.policy([b])[0]
            successors = {c+1:play(*b,c)[0] for c in legal(b[1])}
            net.policy(list(successors.values()))
            estimates = {c:-net.val[t] for c,t in successors.items()}
            classic = search(4)([b])[0]
            action, calls, visits = mcts(net,b,64)
            twins.append(dict(seq=s,scores=scores[s],winning=unique[s],
                              prior=prior.tolist(),greedy=int(prior.argmax())+1,
                              successor_values=estimates,look1=max(estimates,key=estimates.get),
                              root_value=net.val[b],classic=int(classic.argmax())+1,
                              classic_ties=[i+1 for i,x in enumerate(classic) if x],
                              puct64=action+1, calls64=calls, visits64=visits))
        if all(any(x[k]!=x["winning"] for x in twins) for k in ("puct64","classic")):
            for x in twins:
                if x["puct64"] == x["winning"]:
                    continue
                for budget in (256,1024):
                    c,n,v = mcts(net,queries[x["seq"]],budget)
                    x[f"puct{budget}"] = c+1
                    x[f"visits{budget}"] = v
                    if c+1 == x["winning"]:
                        break
        rows.append(twins)
    result = dict(parents=len(parents),candidate_children=len(queries),unique_win=len(unique),
                  pairs=rows,wall_seconds=time.time()-started,hardware=platform.machine(),
                  python=sys.version,dataset_sha256=digest(dataset),model_sha256=digest(model),
                  solver_sha256=digest(solver),selection="first eligible sibling pair per parent")
    (HERE/"siblings.json").write_text(json.dumps(result,indent=2)+"\n")

if __name__ == "__main__":
    main()
