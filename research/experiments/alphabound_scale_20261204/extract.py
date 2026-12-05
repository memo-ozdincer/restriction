import json,subprocess,hashlib,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'consequence_routing'))
from run import parse
repo=Path('/tmp/rrl-qasmb-consequence')
rev='357b942396d5c2b7cbc1c229c585a6ef5ccaebac'
panel={'medium':['bigadder_n18','qft_n18','dnn_n16','qram_n20','multiplier_n15','sat_n11'],
       'large':['adder_n64','adder_n118','qft_n29','qft_n63','dnn_n33','multiplier_n45','bwt_n37']}
out=[]
qdir=HERE/'source_qasm';qdir.mkdir(exist_ok=True)
for part,names in panel.items():
 for name in names:
  path=f'{part}/{name}/{name}.qasm'
  qasm=subprocess.check_output(['git','-C',str(repo),'show',f'{rev}:{path}'])
  p=qdir/(name+'.qasm');p.write_bytes(qasm)
  row=dict(name=name,source=path,git=rev,sha256=hashlib.sha256(qasm).hexdigest())
  t=time.perf_counter()
  try:
   n,g=parse(p);row.update(n=n,gates=len(g),interactions=g,parse_seconds=time.perf_counter()-t)
  except Exception as e:row['error']=repr(e)
  out.append(row)
  print({k:v for k,v in row.items() if k!='interactions'},flush=True)
  (HERE/'inputs.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
