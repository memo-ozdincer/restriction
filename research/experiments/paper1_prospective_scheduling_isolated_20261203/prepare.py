from pathlib import Path
import numpy as np,json,gzip,hashlib
P=Path(__file__).resolve().parent;E=P.parent
def read(p):return json.load(gzip.open(p,'rt') if p.suffix=='.gz' else p.open())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
from parity import inv
paths=[E/'consequence_circuit/confirm.json',E/'consequence_circuit/fresh.json.gz',E/'alphacnot_deep_20261203/larger/8-raw.json.gz']
seen={np.asarray(x,np.uint8).tobytes() for p in paths for x in read(p)['gold']}
pp=E/'paper1_portfolio_objective_20261203/data.npz';d=np.load(pp);seen|={x.tobytes() for x in np.concatenate([d['train'].reshape(-1,8,8),d['test']]).astype(np.uint8)}
previous=E/'paper1_prospective_scheduling_20261203/matrices.npz';d=np.load(previous);seen|={x.tobytes() for x in np.concatenate([d['cal'],d['test'].reshape(-1,8,8)])}
def fresh(seed,count):
 r=np.random.default_rng(seed);m=[]
 while len(m)<count:
  x=r.integers(2,size=(8,8),dtype=np.uint8)
  if x.tobytes() in seen:continue
  try:inv(x)
  except IndexError:continue
  m.append(x);seen.add(x.tobytes())
 return np.asarray(m)
np.savez_compressed(P/'matrices.npz',cal=fresh(903027,64),test=fresh(903028,192).reshape(3,64,8,8))
fr=E/'alphacnot_deep_20261203/larger/8-summary.json';(P/'frames.json').write_text(json.dumps(read(fr)['coords'][1:]))
(P/'input_manifest.json').write_text(json.dumps(dict(exclusions={str(p.relative_to(E)):sha(p) for p in [*paths,pp,previous]},frame_source=sha(fr),frames=sha(P/'frames.json'),matrices=sha(P/'matrices.npz')),indent=2)+'\n')
source=E/'alphacnot_deep_20261203/larger/run.py'
s=source.read_text();g=s[s.index('def greedy('):s.index('def net(')]
(P/'frozen_greedy.py').write_text('import numpy as np\nimport alpha_access as base\n\n'+g)
s=(E/'paper1_prospective_scheduling_20261203/run.py').read_text()
s=s.replace("sys.path.insert(0,str(E/'paper1_compiler_parity_20261203'))\n","").replace('from live import loadmod','import frozen_greedy as alpha')
s=s[:s.index('def matrices():')]+s[s.index('def schedule('):]
s=s.replace("start=time.monotonic();cal,test,exclusions=matrices();np.savez_compressed(H/'matrices.npz',cal=cal,test=test)","start=time.monotonic();manifest=json.load(open(H/'input_manifest.json'));assert manifest['matrices']==sha(H/'matrices.npz');data=np.load(H/'matrices.npz');cal,test=data['cal'],data['test'];exclusions=manifest['exclusions']")
s=s.replace("framepath=E/'alphacnot_deep_20261203/larger/8-summary.json';frames=read(framepath)['coords'][1:]","framepath=H/'frames.json';assert sha(framepath)==manifest['frames'];frames=read(framepath)")
s=s.replace("alpha=loadmod('alpha_schedule',E/'alphacnot_deep_20261203/larger/run.py'); cp=alpha.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl'","cp=H/'checkpoint.pkl'")
s=s.replace("source=E/'consequence_circuit/windows.cpp'","source=H/'windows.cpp'")
s=s.replace('903019','903029')
(P/'run.py').write_text(s)
