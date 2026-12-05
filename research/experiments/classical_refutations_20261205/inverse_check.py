"""Independent all-pairs closure checker for seven unrestricted inverter ANDs."""
from itertools import combinations
from pathlib import Path
import json
from nonlinear import span,extend

r=json.loads(Path('orbit-30.json').read_text())
available=extend(span(r['affine_inputs']),r['first'])
target=span(r['affine_inputs']+r['targets'])
envelope=extend(target,r['first'])
def close(h,e):
    while True:
        products={a&b for a,b in combinations(h,2)}
        new=(products&e)-h
        if not new: return h,products
        h=extend(h,min(new))

h,products=close(available,envelope)
assert not target<=h
representatives={min(p^v for v in h) for p in products-envelope}
hist={}
for p in representatives:
    closed,_=close(extend(h,p),extend(envelope,p))
    assert not target<=closed
    dim=len(closed).bit_length()-1
    hist[dim]=hist.get(dim,0)+1
print(json.dumps(dict(first_orbit=r['first_orbit'],second_classes=len(representatives),
                      final_closed_dimensions=hist)))
