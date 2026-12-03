"""Exact single-layer synthesis between fixed prefix/suffix using counterexamples."""
import argparse
import itertools
import json
from pathlib import Path
import time

from pysat.formula import IDPool
from pysat.solvers import Solver


def execute(word, layers):
    state = word
    for layer in layers:
        for i, j in layer:
            if (state >> i) & 1 and not (state >> j) & 1:
                state ^= (1 << i) | (1 << j)
    return state


def fixed(solver, pool, wires, layers):
    for layer in layers:
        wires = wires.copy()
        for i, j in layer:
            a, b = wires[i], wires[j]
            lo, hi = pool.id(), pool.id()
            for clause in [[-lo,a],[-lo,b],[lo,-a,-b],[hi,-a],[hi,-b],[-hi,a,b]]:
                solver.add_clause(clause)
            wires[i], wires[j] = lo, hi
    return wires


def counterexample(n, layers):
    with Solver(name='cadical195') as s:
        pool = IDPool()
        inputs = [pool.id() for _ in range(n)]
        out = fixed(s, pool, inputs, layers)
        failures = []
        for a,b in zip(out, out[1:]):
            witness = pool.id()
            s.add_clause([-witness,a])
            s.add_clause([-witness,-b])
            failures.append(witness)
        s.add_clause(failures)
        if s.solve():
            positives = set(s.get_model())
            x = sum(1 << i for i,v in enumerate(inputs) if v in positives)
            assert execute(x,layers) != ((1 << x.bit_count())-1) << (n-x.bit_count())
            return x
    return None


class LayerSearch:
    def __init__(self, n, suffix):
        self.n = n
        self.suffix = suffix
        self.s = Solver(name='cadical195')
        self.pool = IDPool()
        self.edges = {e:self.pool.id() for e in itertools.combinations(range(n),2)}
        for i in range(n):
            incident = [v for e,v in self.edges.items() if i in e]
            for a,b in itertools.combinations(incident,2):
                self.s.add_clause([-a,-b])
        self.guards = []

    def example(self, state):
        wires = []
        for i in range(self.n):
            start = (state >> i) & 1
            changes = [v for (a,b),v in self.edges.items()
                       if i in (a,b) and (state >> a)&1 and not (state >> b)&1]
            out = self.pool.id()
            flip = -out if start else out
            self.s.add_clause([-flip,*changes])
            for edge in changes:
                self.s.add_clause([-edge,flip])
            wires.append(out)
        out = fixed(self.s,self.pool,wires,self.suffix)
        guard = self.pool.id()
        self.guards.append(guard)
        for i,wire in enumerate(out):
            self.s.add_clause([-guard,wire if i >= self.n-state.bit_count() else -wire])

    def candidate(self):
        if self.s.solve(assumptions=self.guards):
            positives = set(self.s.get_model())
            return [edge for edge,v in self.edges.items() if v in positives]
        return None

    def minimal_core(self):
        core = list(self.s.get_core())
        for guard in core.copy():
            subset = [g for g in core if g != guard]
            if not self.s.solve(assumptions=subset):
                core = subset
        return [self.guards.index(g) for g in core]


def window(n, network, k):
    before, after = network[:k], network[k+2:]
    search = LayerSearch(n,after)
    history = []
    start = time.monotonic()
    while (layer := search.candidate()) is not None:
        x = counterexample(n,before+[layer]+after)
        if x is None:
            break
        history.append(dict(input=x, state=execute(x,before), layer=layer))
        search.example(history[-1]['state'])
    core = search.minimal_core() if layer is None else []
    search.s.delete()
    return dict(window=k+1, replacement=layer, core=core, history=history,
                seconds=time.monotonic()-start)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('k',type=int)
    args = parser.parse_args()
    network = json.loads(Path('network.json').read_text())
    assert len(network)==13 and sum(map(len,network))==159
    row = window(28,network,args.k)
    Path(f'w{args.k+1:02d}.json').write_text(json.dumps(row)+'\n')
    print(row['window'],len(row['history']),len(row['core']),row['seconds'])
