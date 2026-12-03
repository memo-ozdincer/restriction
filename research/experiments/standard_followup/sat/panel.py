"""Run the preregistered exact panels from the unmodified SATLIB archive."""
from pathlib import Path
import argparse
import hashlib
import json
import platform
import subprocess
import tarfile
import tempfile
import time

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("archive",type=Path)
parser.add_argument("executable")
parser.add_argument("first",type=int)
parser.add_argument("last",type=int)
args = parser.parse_args()
start = time.time()
rows = []
with tarfile.open(args.archive) as archive, tempfile.TemporaryDirectory() as td:
    for i in range(args.first,args.last+1):
        name = f"uf20-0{i}.cnf"
        raw = archive.extractfile(name).read()
        with open(Path(td)/"input.cnf","wb") as file:
            file.write(raw)
        output = subprocess.check_output([args.executable,Path(td)/"input.cnf"],text=True)
        row = dict(instance=name,sha256=hashlib.sha256(raw).hexdigest(),caps={},witness={})
        for line in output.splitlines():
            key,*values=line.split()
            numbers=list(map(int,values))
            if key=="size":
                row["solutions"],row["one_false"]=numbers
            elif key=="cap":
                cap,all_moves,focused=numbers
                row["caps"][cap] = dict(unrestricted=all_moves,focused=focused)
            else:
                cap,*path=numbers
                row["witness"][cap]=path
        rows.append(row)
result=dict(hardware=platform.platform(),archive_sha256=hashlib.sha256(args.archive.read_bytes()).hexdigest(),
            seconds=time.time()-start,rows=rows)
(HERE/f"panel_{args.first}_{args.last}.json").write_text(json.dumps(result,indent=2)+"\n")
