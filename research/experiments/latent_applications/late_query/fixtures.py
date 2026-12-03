"""Fixed safe grammar for independently queried late register values."""
from pathlib import Path
import json
import random

SEED = 1973042

def generate():
    rng = random.Random(SEED)
    cases = []
    for size in [2, 3, 4]:
        for i in range(4):
            while True:
                initial = rng.sample(range(1, 8), 3)
                source = rng.randrange(3)
                new = rng.choice([a for a in range(1, 8) if a not in initial])
                alternate = initial.copy()
                alternate[source] = new
                ops = []
                for _ in range(size):
                    dest = rng.randrange(3)
                    if rng.randrange(3):
                        ops.append((dest, 'copy', rng.choice([v for v in range(3) if v != dest])))
                    else:
                        ops.append((dest, 'literal', rng.randrange(1, 8)))
                states = []
                for init in [initial, alternate]:
                    state = init.copy()
                    for d, op, v in ops:
                        state[d] = state[v] if op == 'copy' else v
                    states.append(state)
                changed = [idx for idx, (x, y) in enumerate(zip(*states)) if x != y]
                if changed and source not in changed:
                    break
            renders = []
            for names in [('x','y','z'), ('a','b','c')]:
                programs = []
                for init, state in zip([initial, alternate], states):
                    lines = [f"{name} = {v}" for name, v in zip(names, init)]
                    for d, op, v in ops:
                        lines.append(f"{names[d]} = {names[v] if op == 'copy' else v}")
                    local = {}
                    exec('\n'.join(lines), {'__builtins__':{}}, local)
                    assert list(map(local.__getitem__, names)) == state
                    programs.append(lines)
                renders.append({'names':names,'programs':programs})
            cases.append({'id':len(cases),'size':size,'changed':changed,
                          'origin':source,'states':states,'renderings':renders})
    return {'seed':SEED,'cases':cases}

if __name__ == '__main__':
    Path(__file__).with_name('fixtures.json').write_text(json.dumps(generate(),indent=2)+'\n')
