"""Independent five-bit cube checker using all 32 evaluation points."""
from itertools import combinations
from pathlib import Path
import json


def expand(signals):
    values = [0]
    for s in signals:
        values += [x ^ s for x in values]
    return values


def product(x,y):
    wide = 0
    for i in range(5):
        if x>>i&1: wide ^= y<<i
    for i in range(8,4,-1):
        if wide>>i&1: wide ^= 37<<(i-5)
    return wide


cube = [product(product(x,x),x) for x in range(32)]
inputs = [(1<<32)-1]+[sum(((x>>i)&1)<<x for x in range(32)) for i in range(5)]
outputs = [sum(((v>>i)&1)<<x for x,v in enumerate(cube)) for i in range(5)]
affine = set(expand(inputs))
target = set(expand(inputs+outputs))
assert len(target)==32*len(affine)
firsts = {min((a&b)^v for v in affine) for a,b in combinations(affine,2)}-{0}
assert len(firsts)==155 and firsts.isdisjoint(target)
dimensions = {}
for p in firsts:
    envelope = target | {t^p for t in target}
    reachable = affine | {t^p for t in affine}
    while True:
        inside = {a&b for a,b in combinations(reachable,2) if (a&b) in envelope}
        new = inside-reachable
        if not new: break
        v = min(new)
        reachable |= {r^v for r in reachable}
    assert not target<=reachable
    dimensions[len(reachable).bit_length()-1]=dimensions.get(len(reachable).bit_length()-1,0)+1

witness = json.loads(Path('gold-exact.jsonl').read_text().splitlines()[-1])['witness']
signals = inputs.copy()
gates = []
for token in witness:
    a,b=map(int,token.split(','))
    coeff=expand(signals)
    gates.append((coeff.index(a),coeff.index(b)))
    signals.append(a&b)
coeff=expand(signals)
output_masks=[coeff.index(v) for v in outputs]
for x in range(32):
    bits=1|(x<<1)
    for j,(a,b) in enumerate(gates):
        bits |= (((a&bits).bit_count() & (b&bits).bit_count())%2)<<(6+j)
    assert sum(((mask&bits).bit_count()%2)<<j for j,mask in enumerate(output_masks))==cube[x]
assert len(gates)==7
print(json.dumps(dict(modulus=37,closed_dimensions=dimensions,coordinate_order='one,x0,x1,x2,x3,x4,g0,...',
                      gates=gates,outputs=output_masks,checked=32)))
