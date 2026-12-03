"""Independently match ordered partial trajectories modulo Hamming isometries."""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
trials = json.loads((ROOT.parent/'code_orbits/raw.json').read_text())['trials']
optimal = json.loads((ROOT.parent/'code_orbits/exact.json').read_text())['words']

def columns(words):
    # After translation to put the first word at zero, the remaining freedom
    # is coordinate permutation. The unordered column multiset is complete.
    normalized = [x ^ words[0] for x in words[1:]]
    return tuple(sorted(sum(((word >> bit) & 1) << i for i,word in enumerate(normalized))
                        for bit in range(10)))

def matches(prefix, parents):
    target = columns(prefix)
    return [t+(x,) for t in parents for x in optimal
            if x not in t and all((x^a).bit_count()==(prefix[-1]^b).bit_count()
                                  for a,b in zip(t,prefix)) and columns(t+(x,)) == target]

def representatives(tuples):
    # Two target tuples differing by a target automorphism induce identical
    # extension signatures. Keep all tuples; count only distinct signatures.
    return {columns(t+(x,)) for t in tuples for x in optimal if x not in t}

def check(code):
    partial = [()]
    prefix = []
    for x in code:
        candidates = matches(prefix+[x], partial)
        if not candidates:
            break
        prefix.append(x)
        partial = candidates
    if len(prefix) == len(code):
        raise ValueError("need a failed trajectory")
    legal = {v for v in range(1024) if all((v^z).bit_count()>=4 for z in prefix)}
    degree = {v: sum((v^z).bit_count()>=4 for z in legal) for v in legal}
    max_degree = max(degree.values())
    signatures = representatives(partial)
    viable = [v for v in sorted(legal) if columns(prefix+[v]) in signatures]
    greedy = [v for v in sorted(legal) if degree[v]==max_degree]
    has_legal_distances = lambda x: all((x^v).bit_count() in (4,6,8) for v in prefix)
    return dict(prefix=prefix,chosen=x,initial_legal=len(legal),degree_chosen=degree[x],
                max_degree=max_degree,greedy=greedy,viable=viable,
                degree_of_viable=dict(Counter(degree[v] for v in viable)),
                legal_distance_filter=sum(has_legal_distances(v) for v in legal),
                greedy_distance_filter=sum(has_legal_distances(v) for v in greedy))

if __name__=='__main__':
    data = [check(t['direct']['words']) for t in trials]
    (ROOT/'forks.json').write_text(json.dumps(data,indent=2)+'\n')
