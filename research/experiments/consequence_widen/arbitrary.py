import itertools
from pysat.card import CardEnc
from retime import Retime


class Arbitrary(Retime):
    def __init__(self, n, core, rank, cap, one=False):
        super().__init__(n, core, rank, cap)
        optional = [v for x in self.contact for v in x.values()]
        old_pairs = []
        for t, slot in enumerate(self.slots):
            fixed = {
                i + (i >= rank)
                for e in self.events
                if e["early"] == e["late"] == t
                for i in e["edge"]
            }
            free = sorted(set(range(n)) - {rank} - fixed)
            for a, b in itertools.combinations(free, 2):
                v = self.pool.id()
                slot.append((v, a, b))
                optional.append(v)
                old_pairs.append(v)
            for i in free:
                self.at_most_one([v for v, a, b in slot if i in (a, b)])
        if one and old_pairs:
            self.s.append_formula(
                CardEnc.atmost(old_pairs, bound=1, vpool=self.pool).clauses
            )
        if cap < len(optional):
            self.s.append_formula(
                CardEnc.atmost(optional, bound=cap, vpool=self.pool).clauses
            )
        for slots in (self.slots, reversed(self.slots)):
            prev = [self.pool.id() for _ in range(n)]
            for i, x in enumerate(prev):
                self.s.add_clause([x if i == rank else -x])
            for slot in slots:
                new = [self.pool.id() for _ in prev]
                incident = [[] for _ in prev]
                for v, a, b in slot:
                    for i in (a, b):
                        self.s.add_clause([-v, -new[i], prev[a], prev[b]])
                        incident[i].append(v)
                for i, x in enumerate(prev):
                    self.s.add_clause([*incident[i], -new[i], x])
                prev = new
            for x in prev:
                self.s.add_clause([x])
