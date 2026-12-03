"""Counterfactual code QA fixtures from a fixed safe arithmetic grammar."""
import hashlib
import itertools
import json
import random
from pathlib import Path

SEED = 776113
VARS = ("x", "y", "z", "w")
RENAMED = ("h", "u", "j", "k")
PAIRS = [(a, b, op) for a, b in itertools.permutations(range(4), 2)
         for op in ("-", "*") if op != "*" or a < b]


def value(a, b, op):
    return (a - b if op == "-" else a * b) % 7


def question(q, names):
    i, j, op = q
    return f"({names[i]} {op} {names[j]}) % 7"


def execute(start, ops):
    state = list(start)
    for dest, left, right, k in ops:
        state[dest] = (state[left] + state[right] + k) % 7
    return state


def render(start, ops, names):
    lines = [f"{', '.join(names)} = {', '.join(map(str, start))}"]
    for dest, left, right, k in ops:
        lines.append(f"{names[dest]} = ({names[left]} + {names[right]} + {k}) % 7")
    return "\n".join(lines)


def generate():
    rng = random.Random(SEED)
    cases = []
    proposals = 0
    while len(cases) < 32:
        proposals += 1
        start = [rng.randrange(7) for _ in VARS]
        ops = [(rng.randrange(4), *rng.sample(range(4), 2), rng.randrange(7)) for _ in range(7)]
        site = rng.randrange(4)
        alt = ops.copy()
        d, a, b, k = alt[site]
        alt[site] = (d, a, b, (k+rng.randrange(1, 7))%7)
        states = [execute(start, code) for code in (ops, alt)]
        if states[0][2] != states[1][2]:
            continue
        queries = []
        for q in PAIRS:
            i, j, op = q
            labels = [value(s[i], s[j], op) for s in states]
            queries.append((q, labels))
        changed = [item for item in queries if item[1][0] != item[1][1]]
        same = [item for item in queries if item[1][0] == item[1][1]]
        if min(len(changed), len(same)) < 3:
            continue
        chosen = rng.sample(changed, 3) + rng.sample(same, 3)
        rng.shuffle(chosen)
        formats = []
        for names in (VARS, RENAMED):
            programs = [render(start, code, names) for code in (ops, alt)]
            formatted = [question(q, names) for q, _ in chosen]
            for idx, program in enumerate(programs):
                namespace = {}
                # Both strings are emitted solely by the fixed grammar above.
                exec(program, {"__builtins__": {}}, namespace)
                assert [namespace[v] for v in names] == states[idx]
                for text, (_, answers) in zip(formatted, chosen):
                    assert eval(text, {"__builtins__": {}}, namespace) == answers[idx]
            formats.append({"programs": programs, "expressions": formatted})
        cases.append(dict(id=len(cases), mutation_index=site, initial=start,
                          public_z=states[0][2], final_states=states,
                          renderings=formats, labels=[v for _,v in chosen]))
    return dict(seed=SEED, proposals=proposals, cases=cases)


if __name__ == "__main__":
    data=generate()
    blob=(json.dumps(data, sort_keys=True, indent=2)+"\n").encode()
    Path(__file__).with_name("fixtures.json").write_bytes(blob)
    print(len(data["cases"]),data["proposals"], hashlib.sha256(blob).hexdigest())
