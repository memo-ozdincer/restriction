"""Extract the selected exact checkpoint inputs, no computation."""
import argparse,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument("source",type=Path);p.add_argument("--out",type=Path,default=Path("reference"));a=p.parse_args()
a.out.mkdir(exist_ok=True,parents=True)
for mode,updates in [('same',[575,600]),('independent',[550,575,600])]:
 f=a.source/f"{mode}-42.json";r=json.loads(f.read_text())
 rows=[c for c in r["captures"] if c["update"] in updates];assert len(rows)==len(updates)
 out=dict(source_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),source=str(f),config=r["config"],captures=rows,source_numpy=r["numpy"],source_platform=r["platform"])
 (a.out/f"{mode}-42.json").write_text(json.dumps(out,separators=(",",":"))+"\n")
