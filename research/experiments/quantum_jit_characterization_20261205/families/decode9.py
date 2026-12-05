import itertools as it,gzip
from pathlib import Path
n=9;pairs=list(it.combinations(range(n),2));idx={p:i for i,p in enumerate(pairs)}
p=Path('graph9c.g6');lines=(p.read_bytes() if p.exists() else gzip.open('graph9c.g6.gz','rb').read()).splitlines();assert len(lines)==261080
for k,line in enumerate(lines):
 assert line[0]-63==n
 bits=[(c-63)>>b&1 for c in line[1:] for b in range(5,-1,-1)]
 mask=sum(bits[t]<<idx[i,j] for t,(i,j) in enumerate((i,j) for j in range(1,n) for i in range(j)))
 print(9,mask,f'mckay{k}')
