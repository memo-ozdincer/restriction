"""Independently check all supplied test paths, ranking and release semantics."""
import gzip
import itertools
import json
import math
from pathlib import Path

def store(path):
    encoded=path.with_suffix('.txt.gz')
    if path.exists():
        encoded.write_bytes(gzip.compress(path.read_bytes(),mtime=0))
        path.unlink()
    return gzip.open(encoded,'rt')

compat=[sum(1<<j for j in range(1024) if (i^j).bit_count()>=4) for i in range(1024)]
def verify(words,at,bin):
    available=(1<<1024)-1
    for t,w in enumerate(words,1):
        assert available>>w&1
        if at!=t or bin>=0:
            d=(available&compat[w]).bit_count()
            better=equal=0
            scan=available
            while scan:
                bit=scan&-scan
                scan ^=bit
                ds=(available&compat[bit.bit_length()-1]).bit_count()
                better+=ds>d;equal+=ds==d
            if at!=t: assert better==0
            else:
                size=available.bit_count()
                lo,hi=bin*size//4,(bin+1)*size//4
                assert max(better,lo)<min(better+equal,max(hi,lo+1))
        available&=compat[w]
    assert available==0

results=[]
for seed in range(3):
    p=[line.split() for line in Path(f'policy{seed}.txt').read_text().splitlines()]
    prob=[float(row[1]) for row in p]
    arm=max(range(160),key=prob.__getitem__)
    fixed=max(range(160),key=lambda a:int(p[a][2]))
    assert math.isclose(sum(prob),1.)
    tr=[dict(hits=0,scores=0) for _ in range(2)]
    with store(Path(f'train{seed}.txt')) as f:
        for l in f:
            i,m,s,a,n,c=map(int,l.split())
            tr[m]['hits']+=n==40;tr[m]['scores']+=c
    arms=[dict(attempts=0,hits=0,scores=0,witness=None) for _ in range(4)]
    with store(Path(f'test{seed}.txt')) as f:
        for l in f:
            i,m,s,t,b,c,*words=map(int,l.split())
            r=arms[m]; r['attempts']+=1;r['scores']+=c
            assert all(0<=w<1024 for w in words)
            assert all((a^z).bit_count()>=4 for a,z in itertools.combinations(words,2))
            if len(words)==40:
                r['hits']+=1
                if r['witness'] is None:
                    verify(words,t,b)
                    r['witness']=dict(seed=s,at=t,bin=b,words=words)
    assert all(a['attempts']==2048 for a in arms)
    results.append(dict(seed=seed,policy_mode=[arm//4+1,arm%4],mass=prob[arm],fit_arm=[fixed//4+1,fixed%4],training=tr,evaluation=arms))
Path('results.json').write_text(json.dumps(results,indent=1)+'\n')
for row in results: print(row['seed'],row['policy_mode'],row['mass'],row['fit_arm'],[r['hits'] for r in row['evaluation']],[r['hits'] for r in row['training']])
