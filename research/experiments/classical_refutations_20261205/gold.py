from collections import Counter
import json
from nonlinear import solve, span
from sorting import rank


def multiply(x,y,n,poly):
    z = 0
    while y:
        if y&1: z ^= x
        y >>= 1
        x <<= 1
        if x>>n: x ^= poly
    return z


def quadratic_rank(values,n):
    return rank([sum((values[(1<<i)^(1<<j)]^values[1<<i]^values[1<<j]^values[0])<<j
                     for j in range(n)) for i in range(n)])


def experiment(name,box,n,budget):
    inputs = [(1<<(1<<n))-1]+[sum(((x>>i)&1)<<x for x in range(1<<n)) for i in range(n)]
    outputs = [sum(((v>>i)&1)<<x for x,v in enumerate(box)) for i in range(n)]
    hist = Counter()
    for mask in range(1,1<<n):
        values = [(x&mask).bit_count()%2 for x in box]
        hist[quadratic_rank(values,n)] += 1
    r = len(span(inputs+outputs)).bit_length()-len(span(inputs)).bit_length()
    for extra in range(budget+1):
        witness,nodes = solve(inputs,outputs,extra)
        print(json.dumps(dict(name=name,n=n,r=r,component_polar_ranks=hist,
                              extra=extra,nodes=nodes,witness=witness)),flush=True)
        if witness is not None: break


# Standard ASCON S-box, five-bit integers in the published order.
ascon = [4,11,31,20,26,21,9,2,27,5,8,18,29,3,6,28,30,19,7,14,0,13,17,24,16,12,1,25,22,10,15,23]
experiment('ASCON',ascon,5,0)
for n,poly in [(5,0b100101),(7,0b10000011)]:
    cube = [multiply(multiply(x,x,n,poly),x,n,poly) for x in range(1<<n)]
    assert len(set(cube))==1<<n
    experiment('Gold cube',cube,n,1 if n==5 else 0)
