import gzip,json,itertools,collections,math,random
from pathlib import Path
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType
from release import init
import release

base=Path(__file__).resolve().parent
ref=[int(l,16) for l in (base.parent/'open_code_departure/published31.txt').read_text().splitlines()[1:]]
mobile=set(json.loads((base/'invariants.jsonl').open().readline())['steps'][-1]['mobile'])
fixed=[w for i,w in enumerate(ref) if i not in mobile]
rows=[json.loads(l) for l in gzip.open(base/'release.jsonl.gz')]
required={x for k in [0,1,2] for x in itertools.combinations(range(len(fixed)),k)}
assert {tuple(r[0]) for r in rows}==required and len(rows)==len(required)
assert all(r[2] is False for r in rows)
boundary=[json.loads(l) for l in gzip.open(base/'boundary.jsonl.gz')]
four={tuple(r[0]) for r in boundary if len(r[0])==4}
assert four==set(itertools.combinations(range(31),4))
assert all(r[2] and all(z[1]==0 for z in r[2]) for r in boundary if len(r[0])==4)
# Rebuild zero/one/two-block universes with a triple ledger and arbitrary-width blocker masks.
ledger={}
for j,w in enumerate(fixed):
    pts=[i for i in range(31) if w>>i&1]
    for t in itertools.combinations(pts,3):assert t not in ledger;ledger[t]=1<<j
pools=collections.defaultdict(list)
for pts in itertools.combinations(range(31),6):
    bad=0
    for t in itertools.combinations(pts,3):
        bad|=ledger.get(t,0)
        if bad.bit_count()>2:break
    else:pools[bad].append(sum(1<<p for p in pts))
tests=[]
rng=random.Random(641)
for d in [[],[0],*rng.sample([r[0] for r in sorted(rows,key=lambda r:r[0]) if len(r[0])==2],20)]:
    words=[w for k in range(len(d)+1) for s in itertools.combinations(d,k) for w in pools[sum(1<<j for j in s)]]
    count=len(mobile)+len(d)
    # Separately place at-most-one constraints on triples, and request the old size and improvement.
    cover=collections.defaultdict(list)
    for i,w in enumerate(words,1):
        for t in itertools.combinations([p for p in range(31) if w>>p&1],3):cover[t].append(i)
    conflicting={(-i,-j) for bucket in cover.values() for i,j in itertools.combinations(bucket,2)}
    pair=[]
    for target in (count,count+1):
        clauses=CardEnc.atleast(list(range(1,len(words)+1)),target,encoding=EncType.totalizer).clauses
        with Solver(name='cadical195',bootstrap_with=list(conflicting)+clauses) as s:pair.append(s.solve())
    assert pair==[True,False];tests.append(dict(released=d,candidates=len(words),results=pair))
(base/'checks.json').write_text(json.dumps(dict(exhaustive_four=len(four),exhaustive_frozen_pairs=len(required)-len(fixed)-1,independent=tests)))
