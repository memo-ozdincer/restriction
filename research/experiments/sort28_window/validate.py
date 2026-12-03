import itertools
import json
from pathlib import Path
from probe import counterexample, execute, window

def matchings(channels):
    if not channels:
        yield []
        return
    a, *others = channels
    yield from matchings(others)
    for b in others:
        for rest in matchings([v for v in others if v != b]):
            yield [(a,b), *rest]

layers = list(matchings(list(range(4))))
tests = 0
for a,b in itertools.product(layers,repeat=2):
    net = [a,b,[(0,2),(1,3)],[(1,2)]]
    o = window(4,net,0)
    solutions = [l for l in layers if all(execute(x,[l]+net[2:]) ==
                 ((1<<x.bit_count())-1)<<(4-x.bit_count()) for x in range(16))]
    assert bool(solutions)==(o['replacement'] is not None)
    tests += 1
    # Exercise different suffixes and attainable states.
    for k in [1,2]:
        o = window(4,net,k)
        assert (o['replacement'] is not None)==any(all(
            execute(x,net[:k]+[l]+net[k+2:])==((1<<x.bit_count())-1)<<(4-x.bit_count())
            for x in range(16)) for l in layers)
        tests += 1
assert counterexample(28,json.loads(Path('network.json').read_text())) is None
print(f'{tests} tiny windows agree with exhaustive enumeration; published network sorts every binary input')
