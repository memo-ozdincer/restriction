import json,sys
from subprocess import run
from time import monotonic


def byte_double(x):
    return (x<<1) ^ (0x11b if x&128 else 0)


rows = [0]*16
for j in range(16):
    a,b = (1<<(j%8),0) if j<8 else (0,1<<(j%8))
    y = (a^byte_double(b)) | ((b^byte_double(a))<<8)
    for i in range(16): rows[i] |= ((y>>i)&1)<<j
transpose = [sum(((v>>i)&1)<<j for j,v in enumerate(rows)) for i in range(16)]
hard = [v for v in transpose if v.bit_count()>2]
support = [i for i in range(16) if any(v>>i&1 for v in hard)]
minor = [sum(((v>>i)&1)<<j for j,i in enumerate(support)) for v in transpose]
reduced = sorted({v for v in minor if v.bit_count()>1})
upper = sum(x.bit_count()-1 for x in transpose)
print(json.dumps(dict(matrix=rows,transposed=transpose,support=support,minor=reduced,upper=upper)),flush=True)
for extra in range(upper-len(transpose)):
    start = monotonic()
    query = f'{len(support)} {extra} 3000000 '+' '.join(map(str,reduced))+'\n'
    result = run([sys.argv[1],'filter'],input=query,text=True,check=True,capture_output=True).stdout.split()
    print(json.dumps(dict(extra=extra,status=result[0],nodes=int(result[1]),seconds=monotonic()-start)),flush=True)
    if result[0]!='UNSAT': break
small = [sum(((v>>i)&1)<<j for j,v in enumerate(reduced)) for i in range(len(support))]
assert all(small)
for extra in range(7):
    query = f'{len(reduced)} {extra} 3000000 '+' '.join(map(str,small))+'\n'
    result = run([sys.argv[1],'filter'],input=query,text=True,check=True,capture_output=True).stdout.split()
    base = len({v for v in small if v.bit_count()>1})
    if result[0]=='SAT':
        have = {1<<i for i in range(len(reduced))}
        for op in result[2:]:
            a,b,c = map(int,op.split(','))
            assert a in have and b in have and a^b==c
            have.add(c)
        assert set(small)<=have
    print(json.dumps(dict(transpose_minor=small,extra=extra,base=base,status=result[0],
                          nodes=int(result[1]),witness=result[2:])),flush=True)
    if result[0]!='UNSAT': break
