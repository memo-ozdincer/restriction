"""Sum exact probabilities of greedy completions over all extending optimal codes."""
import itertools
import json
import sys
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from fork import matches, optimal
from release import ALL, COMPAT
root=Path(__file__).resolve().parent

def completions(prefix):
    tuples=[()]
    for end in range(1,len(prefix)+1):
        tuples=matches(prefix[:end],tuples)
    def pattern(words,b):
        return tuple(((w^words[0])>>b)&1 for w in words[1:])
    original=defaultdict(list)
    for b in range(10): original[pattern(prefix,b)].append(b)
    targets=set()
    for t in tuples:
        other=defaultdict(list)
        for b in range(10): other[pattern(t,b)].append(b)
        keys=list(original)
        for maps in itertools.product(*(itertools.permutations(original[k]) for k in keys)):
            pairs=[(u,v) for k,values in zip(keys,maps) for u,v in zip(other[k],values)]
            moved=frozenset(prefix[0]^sum(((w^t[0])>>u&1)<<v for u,v in pairs) for w in optimal)
            assert set(prefix)<=moved
            targets.add(moved)
    return sorted(tuple(sorted(g)) for g in targets)

def bits(mask):
    while mask:
        bit=mask&-mask
        yield bit.bit_length()-1
        mask^=bit

@lru_cache(maxsize=100000)
def greedy_options(active):
    choices=[((active&COMPAT[v]).bit_count(),v) for v in bits(active)]
    best=max(d for d,v in choices)
    return tuple(v for d,v in choices if d==best)

def probability(prefix,targets):
    active=ALL
    for x in prefix: active&=COMPAT[x]
    out=[]
    for t in targets:
        target=sum(1<<v for v in t)
        @lru_cache(maxsize=None)
        def finish(legal):
            # Every reachable state still contains all unchosen solution words.
            # If only solution words remain, all future choices complete this target.
            if not legal&~target: return Fraction(1)
            options=greedy_options(legal)
            return sum((finish(legal&COMPAT[v]) for v in options if target>>v&1),Fraction())/len(options)
        p=finish(active)
        out.append(dict(words=t,p=str(p),states=finish.cache_info().currsize))
    return out

if __name__=='__main__':
    step=int(sys.argv[1])
    if step==7:
        seq=json.loads((root/'one.json').read_text())['words'][:7]
        optima=completions(seq)
        moves=[seq[-1]]
    else:
        seq=json.loads((root/'branch_results.json').read_text())[0]['path']
        optima=completions(seq[:-1])
        moves=sorted(set.union(*(set(g) for g in optima))-set(seq[:-1]))
    rows=[]
    for m in moves:
        selected=[t for t in optima if m in t]
        result=probability(seq[:-1]+[m],selected)
        p=sum((Fraction(r['p']) for r in result),Fraction())
        print(m,str(p),len(result),flush=True)
        rows.append(dict(move=m,p=str(p),completions=result))
    (root/f'probabilities_{step}.json').write_text(json.dumps(rows,indent=2)+'\n')
