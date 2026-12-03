import argparse
import concurrent.futures
import hashlib
import json
import math
import os
import platform
import subprocess
import time
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("raw", type=Path)
parser.add_argument("exact", type=Path)
parser.add_argument("--workers", type=int, default=50)
args = parser.parse_args()
target = json.loads(args.exact.read_text())["words"]
trajectories = [t["direct"]["words"] for t in json.loads(args.raw.read_text())["trials"]]
trajectories.append([x ^ 73 for x in target[:36]])
start = time.monotonic()
subprocess.run(["c++","-O3","-std=c++17","enumerate.cpp","-o","enumerate"],check=True)
for i, words in enumerate(trajectories):
    assert len(words)==36 and len(set(words))==36
    Path(f"input-{i}").write_text(" ".join(map(str,target+words)))

def invoke(pair):
    i, shard = pair
    subprocess.run(["./enumerate",str(shard),f"input-{i}",f"out-{i}-{shard}"],check=True)

with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
    list(pool.map(invoke, [(i,s) for i in range(5) for s in range(10)]))

cases = []
for i, code in enumerate(trajectories):
    combined = [[0]*37 for _ in range(3)]
    best = -1
    for shard in range(10):
        meta, *rows = [list(map(int,line.split())) for line in Path(f"out-{i}-{shard}").read_text().splitlines()]
        assert meta[0]==math.factorial(9)
        score = max(k for k,v in enumerate(rows[0]) if v)
        if score>best:
            best = score
            _, shift, *perm = meta
            inverse = lambda x: sum(((x >> p) & 1) << b for b,p in enumerate(perm))
            witness = sorted(inverse(x ^ shift) for x in target)
            assert len(set(witness)&set(code))==best
        for aggregate, row in zip(combined,rows,strict=True):
            for k,n in enumerate(row): aggregate[k] += n
    assert all(sum(row)==math.factorial(10)*1024 for row in combined)
    assert min((a^b).bit_count() for a in witness for b in witness if a!=b)==4
    cases.append(dict(case=i,trajectory=code,witness=witness,overlap=best,
                      maximum_overlap_histogram=combined[0],prefix_histogram=combined[1],
                      reverse_prefix_histogram=combined[2]))
assert cases[-1]["overlap"]==36
summary = dict(host=platform.node(),cpu=platform.machine(),platform=platform.platform(),seconds=time.monotonic()-start,
               job=os.environ.get("SLURM_JOB_ID"),compiler=subprocess.check_output(["c++","--version"],text=True).splitlines()[0],
               input_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (args.raw,args.exact)},
               cases=cases)
Path("results.json").write_text(json.dumps(summary,indent=2)+"\n")
