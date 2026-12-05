import gzip
import itertools
import json
import multiprocessing
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

base=Path(__file__).resolve().parent
prior=base.parent/'consequence_codes'
sys.path.insert(0,str(prior))
from release import solve_clique

def branches(groups, chosen=()):
    if not groups:
        yield frozenset(chosen)
        return
    g,*rest=groups
    need=max(0,2-sum(x in g for x in chosen))
    feasible=[x for x in g if x not in chosen and all((x&y).bit_count()<=2 for y in chosen)]
    for add in itertools.combinations(feasible,need):
        if len(add)<2 or (add[0]&add[1]).bit_count()<=2:
            yield from branches(rest,chosen+add)

def solve(triple):
    kept=[v for i,v in enumerate(core) if i not in triple]
    eligible=[v for k in range(4) for s in itertools.combinations(triple,k) for v in pools[s]]
    target=160-len(kept)
    groups=[[v for v in eligible if v not in core_set and (v&core[i]).bit_count()>2] for i in triple]
    seen=set();nodes=0;answer=False;witness=[]
    for chosen in branches(sorted(groups,key=len)):
        if chosen in seen:continue
        seen.add(chosen)
        opts=[v for v in eligible if v not in chosen and all((v&c).bit_count()<=2 for c in chosen)]
        answer,steps,hit=solve_clique(opts,target-len(chosen),200000)
        nodes+=steps
        if answer is True:
            witness=kept+list(chosen)+hit
            break
        if answer is None or nodes>=200000:
            answer,steps,hit=solve_clique(eligible,target,200000)
            nodes+=steps
            if answer is True:witness=kept+hit
            break
    if answer is True:
        assert len(witness)==160 and all(w.bit_count()==6 for w in witness)
        assert all((v&w).bit_count()<=2 for v,w in itertools.combinations(witness,2))
    return triple,answer,nodes,len(seen),witness

if __name__=='__main__':
    raw=[int(x,16) for x in (base.parent/'open_code_departure/published31.txt').read_text().splitlines()[1:]]
    root=json.loads((prior/'invariants.jsonl').read_text().splitlines()[0])
    core=[v for i,v in enumerate(raw) if i not in root['steps'][-1]['mobile']]
    core_set=set(core)
    pools=defaultdict(list)
    binary=base/'pool'
    subprocess.run(['c++','-O3','-std=c++17',str(prior/'pool.cpp'),'-o',str(binary)],check=True)
    for line in subprocess.check_output([str(binary)],input=' '.join(map(str,core)),text=True).splitlines():
        w,*s=map(int,line.split())
        pools[tuple(s)].append(w)
    marks=gzip.decompress((base/'shell.bin.gz').read_bytes())
    tasks=[s for s,mark in zip(itertools.combinations(range(148),3),marks,strict=True) if mark==2]
    assert len(tasks)==1616
    with multiprocessing.get_context('fork').Pool(int(os.environ.get('SLURM_CPUS_PER_TASK',4))) as pool:
        for row in pool.imap(solve,tasks,chunksize=2):
            print(json.dumps(row),flush=True)
            if row[1] is True:break
