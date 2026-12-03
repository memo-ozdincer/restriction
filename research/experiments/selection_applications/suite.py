from pathlib import Path
import hashlib
import numpy as np

BASE=Path('/tmp/rrl-mds-base')
CIRCS=Path('/tmp/rrl-circulant-synth')

def rows_of(bits,n):
    return np.array([[(v>>i)&1 for i in range(n)] for v in bits],np.uint8)

def apply(n,ops):
    rows=[1<<i for i in range(n)]
    for c,t in ops: rows[t]^=rows[c]
    return rows

def encode(x):
    return [sum(int(b)<<j for j,b in enumerate(row)) for row in x]

def supplied(name,x):
    n=len(x);desired=encode(x);out=[]
    paths=list((CIRCS/'results').glob('*/'+name+'.txt'))
    if name=='AES': paths+=list((CIRCS/'results').glob('*/AES(2).txt'))
    for path in sorted(paths):
        nums=list(map(int,path.read_text().split()))
        ops=list(zip(nums[::2],nums[1::2]))
        actual=apply(n,ops)
        entry=dict(file=str(path.relative_to(CIRCS)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),gates=len(ops))
        if sorted(actual)==sorted(desired):
            corrected=list(ops)
            for i,row in enumerate(desired):
                if actual[i]!=row:
                    j=actual.index(row)
                    corrected.extend([(i,j),(j,i),(i,j)])
                    actual[i],actual[j]=actual[j],actual[i]
            assert apply(n,corrected)==desired
            entry['forward']=corrected
        out.append(entry)
    return out

def build(widths):
    roots=[]
    for f in sorted((BASE/'matrices_bp_format').glob('*.txt')):
        nums=list(map(int,f.read_text().split()));nm,n,m=nums[:3]
        if n not in widths:continue
        assert nm==1 and m==n and len(nums)==3+n*n
        x=np.array(nums[3:],np.uint8).reshape(n,n)
        roots.append(dict(name=f.stem,n=n,kind='published',x=x.tolist(),source=hashlib.sha256(f.read_bytes()).hexdigest(),references=supplied(f.stem,x)))
    if 64 in widths:return roots
    for n in sorted(widths):
        gray=[(i,i+1) for i in reversed(range(n-1))]
        witnesses={'adjacent_difference':gray,'prefix':gray[::-1]}
        if n in (16,32):
            witnesses['polar']=[(i+(1<<bit),i) for bit in range(n.bit_length()-1) for i in range(n) if not i&(1<<bit)]
        if n==24:
            def word(i):
                v=1<<(11+i)
                rem=v
                g=sum(1<<t for t in (0,1,5,6,7,9,11))
                for k in range(22,10,-1):
                    if (rem>>k)&1:rem^=g<<(k-11)
                w=v|rem
                return w|((w.bit_count()%2)<<23)
            words=[word(i) for i in range(12)]
            weights=[sum(0 for _ in [])]
            for w in words: weights += [v^w for v in weights]
            assert min(z.bit_count() for z in weights[1:])==8
            witnesses['extended_golay']=[(i,12+j) for i,w in enumerate(words) for j in range(12) if (w>>(23 if j==11 else j))&1]
        for name,ops in witnesses.items():
            roots.append(dict(name=name,n=n,kind='analytic',x=rows_of(apply(n,ops),n).tolist(),references=[dict(file='canonical',forward=ops,gates=len(ops))]))
    return roots
