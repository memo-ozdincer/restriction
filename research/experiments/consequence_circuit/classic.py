"""Off-the-shelf PyZX circuit optimization with explicit SWAP decomposition."""
import gzip
import json
import time
from pathlib import Path
import pyzx
from pyzx import Circuit, optimize
from run import verify

D=Path(__file__).resolve().parent
rows=json.load(gzip.open(D/'rows.json.gz'))
records=[]
for r in rows:
    c=Circuit(r['width'])
    for a in r['base']: c.add_gate('CNOT',a//8,a%8)
    record={}
    for swaps in (True,False):
        start=time.monotonic()
        circ=optimize.basic_optimization(c,do_swaps=swaps)
        path=[]
        for g in circ.gates:
            a=8*g.control+g.target
            if g.name=='CNOT': path.append(a)
            elif g.name=='SWAP':path.extend([a,8*g.target+g.control,a])
            else:raise RuntimeError(g.name)
        elapsed=time.monotonic()-start
        verify(r['gold'],path)
        record[str(swaps)]=dict(path=path,seconds=elapsed)
    records.append(record)
with gzip.GzipFile(D/'pyzx.json.gz','wb',mtime=0) as f:
    f.write(json.dumps(dict(version=pyzx.__version__,records=records),separators=(',',':')).encode())
