"""Can the entire 1,616-case conclusion survive removal of the cover assumption?
Reconstruct pools by triple incidence and query the existing independent native
clique solver on unrestricted completions. A disagreement voids the claim.
"""
from collections import defaultdict
from pathlib import Path
import gzip
import itertools
import json
import subprocess
import tempfile
import time

here=Path(__file__).resolve().parent
prior=here.parent/'consequence_codes'
raw=[int(x,16) for x in (here.parent/'open_code_departure/published31.txt').read_text().splitlines()[1:]]
mobile=json.loads((prior/'invariants.jsonl').read_text().splitlines()[0])['steps'][-1]['mobile']
core=[v for i,v in enumerate(raw) if i not in mobile]
ledger={}
for i,w in enumerate(core):
    for t in itertools.combinations([b for b in range(31) if w>>b&1],3):
        assert t not in ledger
        ledger[t]=1<<i
pools=defaultdict(list)
start=time.monotonic()
for pts in itertools.combinations(range(31),6):
    mask=0
    for t in itertools.combinations(pts,3):
        mask|=ledger.get(t,0)
        if mask.bit_count()>3:break
    else:pools[mask].append(sum(1<<b for b in pts))
marks=gzip.decompress((here/'shell.bin.gz').read_bytes())
survivors=[s for s,c in zip(itertools.combinations(range(148),3),marks,strict=True) if c==2]
saved=[json.loads(x) for x in gzip.open(here/'survivors.jsonl.gz')]
assert survivors==[tuple(r[0]) for r in saved] and all(r[1] is False for r in saved)
root=set(raw)
nodes=0
with tempfile.TemporaryDirectory() as folder:
    binary=Path(folder)/'clique'
    # Some unrestricted triple pools exceed the original 512-vertex capacity.
    # Increase only the fixed array capacities and input guard.
    src=Path(folder)/'clique.cpp'
    src.write_text((prior/'clique.cpp').read_text().replace('uint64_t,8>', 'uint64_t,32>').replace('512','2048'))
    subprocess.run(['c++','-O3','-std=c++17',str(src),'-o',str(binary)],check=True)
    # Include contrasting bitmap verdicts as negative controls for the shell filter.
    for s in survivors+[(0,1,11),(0,7,13)]:
        words=[w for k in range(4) for t in itertools.combinations(s,k) for w in pools[sum(1<<b for b in t)]]
        assert sum(w in root for w in words)==14 and len(words)<=2048
        query=f'{len(words)} 0\n'+''.join(f'{w} {int(w in root)}\n' for w in words)
        result=subprocess.check_output([str(binary)],input=query,text=True).split()
        assert result[2]=='0'
        nodes+=int(result[0])
print(json.dumps(dict(survivors=len(survivors),controls=2,nodes=nodes,seconds=time.monotonic()-start)))
