import json,hashlib,sys,gzip
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'consequence_routing'))
from run import parse,replay
rows=json.load(open(here/'inputs.json'));out=[]
for r in rows:
 if 'error'in r:continue
 q=here/'source_qasm'/(r['name']+'.qasm')
 assert hashlib.sha256(q.read_bytes()).hexdigest()==r['sha256']
 n,g=parse(q);assert n==r['n'] and list(map(list,g))==r['interactions']
 checked=[]
 p=here/'remote_out'/'out'/(r['name']+'.json')
 if not p.exists():p=p.with_suffix('.json.gz')
 if p.exists():
  raw=json.load(gzip.open(p,'rt') if p.suffix=='.gz' else open(p));assert replay(n,g,raw['events'])==raw['route'];checked.append(raw['route'])
 p=here/'fallback_out'/(r['name']+'.json')
 if p.exists():
  raw=json.load(open(p));assert replay(n,g,raw['events'])==raw['decoded'];checked.append(raw['decoded'])
 out.append(dict(name=r['name'],sha256=r['sha256'],gates=len(g),replayed_routes=checked))
 print(out[-1],flush=True)
(here/'qasm_recheck.json').write_text(json.dumps(out,indent=2)+'\n')
