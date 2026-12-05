"""Necessary joint two-cover condition for an improvement outside a proven shell."""
import gzip
import hashlib
import itertools
import json
import math
import subprocess
import tempfile
import time
from collections import defaultdict,Counter
from pathlib import Path

here=Path(__file__).resolve().parent
prior=here.parent/'consequence_codes'

def cover(groups,chosen=()):
    # Each group is the set of exterior words blocking one fixed word.
    if not groups:return True
    group,*rest=groups
    hit=sum(w in group for w in chosen)
    if hit>=2:return cover(rest,chosen)
    candidates=[w for w in group if w not in chosen and all((w&v).bit_count()<=2 for v in chosen)]
    for extra in itertools.combinations(candidates,2-hit):
        if len(extra)==2 and (extra[0]&extra[1]).bit_count()>2:continue
        if cover(rest,chosen+extra):return True
    return False

if __name__=='__main__':
    start=time.monotonic()
    words=[int(x,16) for x in (here.parent/'open_code_departure/published31.txt').read_text().splitlines()[1:]]
    root=json.loads((prior/'invariants.jsonl').read_text().splitlines()[0])
    core=[w for i,w in enumerate(words) if i not in root['steps'][-1]['mobile']]
    assert len(core)==148
    with gzip.open(prior/'release.jsonl.gz','rt') as f:
        pairs={tuple(s) for s,_,answer,_,_ in map(json.loads,f) if answer is False and len(s)==2}
    assert pairs==set(itertools.combinations(range(148),2))
    pools=defaultdict(list)
    with tempfile.TemporaryDirectory() as folder:
        binary=Path(folder)/'pool'
        subprocess.run(['c++','-O3','-std=c++17',str(prior/'pool.cpp'),'-o',str(binary)],check=True)
        raw=subprocess.check_output([str(binary)],input=' '.join(map(str,core)),text=True)
    fixed=set(core)
    for line in raw.splitlines():
        w,*blockers=map(int,line.split())
        if blockers and w not in fixed:pools[tuple(blockers)].append(w)
    marks=bytearray();samples={}
    for a,b,c in itertools.combinations(range(len(core)),3):
        triple=pools[a,b,c]
        groups=[pools[a,]+pools[a,b]+pools[a,c]+triple,
                pools[b,]+pools[a,b]+pools[b,c]+triple,
                pools[c,]+pools[a,c]+pools[b,c]+triple]
        groups.sort(key=len)
        if any(not cover([g]) for g in groups):code=0
        elif not cover(groups):code=1
        else:code=2
        marks.append(code)
        if code not in samples:
            distinct=set(itertools.chain.from_iterable(groups))
            # Independent enumeration of all compatible subsets up to six members.
            ok=False
            for k in range(2,min(6,len(distinct))+1):
                for chosen in itertools.combinations(distinct,k):
                    if all(len(set(chosen)&set(g))>=2 for g in groups) and all(
                        (u&v).bit_count()<=2 for u,v in itertools.combinations(chosen,2)):
                        ok=True;break
                if ok:break
            assert ok==(code==2)
            samples[code]=[a,b,c]
    assert len(marks)==math.comb(148,3)
    (here/'shell.bin.gz').write_bytes(gzip.compress(bytes(marks),mtime=0))
    print(json.dumps(dict(seconds=time.monotonic()-start,counts=dict(Counter(marks)),samples=samples,
                          sha256=hashlib.sha256(marks).hexdigest())))
