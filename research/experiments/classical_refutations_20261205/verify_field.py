"""Check both seven-gate circuits and their 14-gate composition on every input."""
from pathlib import Path
from itertools import product
import json

def mul(a,b):
    raw=0
    for i,j in product(range(5),repeat=2):
        if (a>>i)&(b>>j)&1: raw ^= 1<<(i+j)
    for k in range(8,4,-1):
        if raw>>k&1: raw ^= 37<<(k-5)
    return raw

def power(x,k):
    y=1
    for _ in range(k): y=mul(y,x)
    return y

def span(signals):
    tables=[0]
    for t in signals: tables.extend([t^v for v in tables])
    return tables

def decode(path,exponent):
    signals=[2**32-1]+[sum(((x>>i)&1)<<x for x in range(32)) for i in range(5)]
    gates=[]
    records=list(map(json.loads,Path(path).read_text().splitlines()))
    for op in records[-1]['witness']:
        a,b=map(int,op.split(','))
        options=span(signals)
        gates.append([options.index(a),options.index(b)])
        signals.append(a&b)
    assert len(gates)==7
    options=span(signals)
    out=[options.index(sum(((power(x,exponent)>>i)&1)<<x for x in range(32))) for i in range(5)]
    return gates,out

def evaluate(circuit,x):
    gates,out=circuit
    wires=1|(x<<1)
    for i,(a,b) in enumerate(gates):
        wires |= (((a&wires).bit_count()%2)*((b&wires).bit_count()%2))<<(6+i)
    return sum(((o&wires).bit_count()%2)<<j for j,o in enumerate(out))

cube=decode('gold-exact.jsonl',3)
fifth=decode('exact-5.jsonl',5)
for x in range(32):
    u=evaluate(cube,x)
    assert u==power(x,3) and evaluate(fifth,x)==power(x,5)
    v=evaluate(fifth,u)
    inverse=mul(v,v)
    assert inverse==power(x,30) and mul(x,inverse)==int(x!=0)
print(json.dumps(dict(cube=cube,fifth=fifth,inversion_ANDs=14,checked=32)))
