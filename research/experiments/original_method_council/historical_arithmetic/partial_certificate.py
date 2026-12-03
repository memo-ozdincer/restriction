from pathlib import Path
from fractions import Fraction as Q
import json,itertools,sys,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from audit import cert,q
policy=cert.FILE
W={k:q(v) for k,v in json.loads(policy.read_text())['weights'].items()};D=tuple((row[1]-row[0],) for row in W['out']);OB=(W['ob'][1]-W['ob'][0],)

def P(children,t):
 z=cert.FULL
 for _ in range(t):z=cert.step(W,z,2,children)
 return z

def check(z):
 assert all(x<=y for x,y in zip(z[0],z[1]))
 assert cert.contained(z,cert.FULL)

def read(z):return cert.addconst(cert.boxlin(z,D),OB)

partial={};newrows=[]
for k in ('L0','G11'):
 z=P([cert.B[k],cert.FULL],2);check(z)
 assert cert.contained(cert.step(W,z,2,[cert.B[k],cert.FULL]),z)
 assert read(z)[0][0]>Q('.17')
 # Orthogonal tightening by running 6 ticks rather than 2, still exact invariant.
 zz=P([cert.B[k],cert.FULL],6);check(zz);assert cert.contained(zz,z)
 assert cert.contained(cert.step(W,zz,2,[cert.B[k],cert.FULL]),zz)
 assert read(zz)[0][0]>Q('.17')
 partial['P2'+k]=z;partial['P6'+k]=zz
 newrows.extend([dict(name='P2'+k,box=cert.floats(z),exact_box=[[str(v) for v in row] for row in z],margin=float(read(z)[0][0])),dict(name='P6'+k,box=cert.floats(zz),exact_box=[[str(v) for v in row] for row in zz],margin=float(read(zz)[0][0]))])
allboxes=cert.B|partial
rows=[]
ones=['L1','G00','G01']+list(partial)
for u,v in itertools.combinations_with_replacement(ones,2):
 if u not in partial and v not in partial:continue
 C=[allboxes[u],allboxes[v]];target=cert.B['G11'];inv=cert.contained(cert.step(W,target,2,C),target);z=cert.FULL;entry=None;early=None
 for i in range(1,51):
  z=cert.step(W,z,2,C);check(z)
  if early is None and read(z)[1][0]<Q('-.17') and cert.contained(cert.step(W,z,2,C),z):early=i
  if cert.contained(z,target) and inv:entry=i;break
 rows.append(dict(children=[u,v],target='G11',entry=entry,target_invariant=inv,readout_only=early,final=cert.floats(z),final_readout=cert.floats(read(z))))
for u,v in itertools.product(('L0','G11'),partial):
 C=[allboxes[u],allboxes[v]];target=cert.B['G01'];inv=cert.contained(cert.step(W,target,2,C),target);z=cert.FULL;entry=None;early=None
 for i in range(1,51):
  z=cert.step(W,z,2,C);check(z)
  if early is None and read(z)[0][0]>Q('.17') and cert.contained(cert.step(W,z,2,C),z):early=i
  if cert.contained(z,target) and inv:entry=i;break
 rows.append(dict(children=[u,v],target='G01',entry=entry,target_invariant=inv,readout_only=early,final=cert.floats(z),final_readout=cert.floats(read(z))))
output=dict(policy_sha256=hashlib.sha256(policy.read_bytes()).hexdigest(),new_classes=newrows,pairs=rows)
(ROOT/'partial_certificate.json').write_text(json.dumps(output,indent=2)+'\n')
for r in newrows:print(r['name'],r['margin'],r['box'])
for r in rows:print(r['children'],r['target'],r['entry'],r['target_invariant'],r['readout_only'])
