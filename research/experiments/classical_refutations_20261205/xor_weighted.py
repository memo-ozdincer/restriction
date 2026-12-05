from math import comb
from xor import bounds
import gzip,json

for n in (4,5):
    total = improved = 0
    for row in gzip.open(f'xor{n}.tsv.gz','rt'):
        raw,d = row.rstrip('\n').split('\t')
        targets = [int(x) for x in raw.split()]
        k = len(targets)
        multiplicity = sum((-1)**j * comb(k,j)*(n+1+k-j)**n for j in range(k+1))
        total += multiplicity
        if k+min(int(d)-k,2)>bounds(targets): improved += multiplicity
    assert total==1<<(n*n)
    print(json.dumps(dict(n=n,total=total,improved=improved)))
