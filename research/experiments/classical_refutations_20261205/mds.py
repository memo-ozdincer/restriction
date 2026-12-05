from itertools import combinations
import json
from time import monotonic
from xor import search


def remainder(a,b):
    while a.bit_length()>=b.bit_length():
        a ^= b << (a.bit_length()-b.bit_length())
    return a


def verify_irreducible(f,m):
    # Every reducible degree-m polynomial has a factor of degree at most m/2.
    for k in range(1,m//2+1):
        for g in range((1<<k)+1,2<<k,2):
            assert remainder(f,g)


def rows_for(m,k):
    poly = (1<<m)|(1<<k)|1
    verify_irreducible(poly,m)
    rows = [0]*(2*m)
    for j in range(2*m):
        a,b = (1<<(j%m),0) if j<m else (0,1<<(j%m))
        outputs = (a^remainder(b<<1,poly),b^remainder(a<<1,poly))
        for h,out in enumerate(outputs):
            for i in range(m):
                rows[h*m+i] |= ((out>>i)&1)<<j
    return rows


for m,k in [(4,1),(5,2),(7,1),(9,4),(15,1)]:
    rows = rows_for(m,k)
    inputs = frozenset(1<<i for i in range(2*m))
    targets = frozenset(rows)
    upper = sum(v.bit_count()-1 for v in rows)
    start = monotonic()
    stats = [search(inputs,targets,i) for i in range(2)]
    print(json.dumps(dict(m=m,k=k,inputs=2*m,targets=rows,trivial=len(targets),
                          naive_upper=upper,decisions=stats,seconds=monotonic()-start)),flush=True)
