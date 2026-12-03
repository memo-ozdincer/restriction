"""Run the registered discovery and held-out panel one stage at a time."""
import concurrent.futures
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

root, binary, stage=sys.argv[1:]
root=Path(root)
ids=range(1,13) if stage=='discovery' else range(13,45)
def run(task):
    idx,arm=task
    cnf=next(root.rglob(f'uf250-0{idx}.cnf'))
    if arm==0: sha=hashlib.sha256(cnf.read_bytes()).hexdigest()
    cmd=[binary,'-m10000',str(cnf),str(700000+100*idx)]
    output=subprocess.check_output(cmd,env={**os.environ,'DEPARTURE_ARM':str(arm),'DEPARTURE_SEEDS':'32'},text=True)
    rows=[]
    for line in output.splitlines():
        if not line.startswith('RESULT '):continue
        _,seed,arm_code,flips,remaining,best,trigger,native,chosen,neutral,esc,checks,start,end,*trace=line.split()
        row=dict(zip(['seed','arm','flips','remaining','best','trigger','native','chosen','neutral','two_flip','checks'],
            map(int,[seed,arm_code,flips,remaining,best,trigger,native,chosen,neutral,esc,checks])))
        row.update(formula=idx, pre=start,end=end,trace=list(map(int,trace[0].split(','))) if trace else [])
        if arm==0:row['cnf_sha256']=sha
        rows.append(row)
    assert len(rows)==32
    return rows

started=time.monotonic()
jobs=[(i,a) for i in ids for a in range(4)]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool, gzip.open(stage+'.jsonl.gz','wt') as out:
    for rows in pool.map(run,jobs):
        for r in rows: out.write(json.dumps(r,separators=(',',':'))+'\n')
print(stage, time.monotonic()-started)
