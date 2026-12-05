"""Check symmetry of the first nonlinear gate before reducing the search."""
from itertools import combinations
import sys
import json


def times(x,y):
    z = 0
    while y:
        if y & 1: z ^= x
        y >>= 1
        x <<= 1
        if x&32: x ^= 37
    return z


def compose(f,p):
    return sum(((f>>y)&1)<<x for x,y in enumerate(p))


def span(values):
    s={0}
    for x in values: s |= {x^v for v in s}
    return s


coords=[sum(((x>>j)&1)<<x for x in range(32)) for j in range(5)]
linear=span(coords)
aff=linear|{v^0xffffffff for v in linear}
exponent = int(sys.argv[1]) if len(sys.argv)>1 else 3
def power(x):
    v = 1
    for _ in range(exponent): v = times(v,x)
    return v
cube=[power(x) for x in range(32)]
target=span([sum(((v>>j)&1)<<x for x,v in enumerate(cube)) for j in range(5)])
def rep(t): return min(t^v for v in aff)
all_first={rep(a&b) for a,b in combinations(linear-{0},2)}
first=coords[0]&coords[1]
orbit=set()
for a in range(1,32):
    p=[times(a,x) for x in range(32)]
    for k in range(5):
        assert {compose(t,p) for t in target}==target
        assert {compose(t,p) for t in linear}==linear
        orbit.add(rep(compose(first,p)))
        p=[times(x,x) for x in p]
assert orbit==all_first and len(orbit)==155
print(json.dumps(dict(first=first,affine_inputs=[0xffffffff]+coords,targets=sorted(target),
                      first_orbit=len(orbit))))
