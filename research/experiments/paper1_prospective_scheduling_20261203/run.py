from pathlib import Path
import sys, os, json, gzip, time, hashlib, itertools
for _v in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS"):os.environ[_v]="1"

import numpy as np
H=Path(__file__).resolve().parent; E=H.parent
sys.path.insert(0,str(E/'paper1_compiler_parity_20261203'))
from parity import orient,unframe,verify,inv,read
from live import loadmod
from postprocess import Compiler
from pyzx.linalg import Mat2
from collections import defaultdict
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,obj):
 with gzip.GzipFile(p,'wb',mtime=0) as f:f.write(json.dumps(obj,separators=(',',':')).encode())
def matrices():
 paths=[E/'consequence_circuit/confirm.json',E/'consequence_circuit/fresh.json.gz',E/'alphacnot_deep_20261203/larger/8-raw.json.gz']
 seen={np.asarray(x,np.uint8).tobytes() for p in paths for x in read(p)['gold']}
 pp=E/'paper1_portfolio_objective_20261203/data.npz';d=np.load(pp);seen|={x.tobytes() for x in np.concatenate([d['train'].reshape(-1,8,8),d['test']]).astype(np.uint8)}
 def fresh(seed,count):
  r=np.random.default_rng(seed);m=[]
  while len(m)<count:
   x=r.integers(2,size=(8,8),dtype=np.uint8)
   if x.tobytes() in seen:continue
   try:inv(x)
   except IndexError:continue
   m.append(x);seen.add(x.tobytes())
  return np.asarray(m)
 return fresh(903017,64),fresh(903018,192).reshape(3,64,8,8),{str(p):sha(p) for p in [*paths,pp]}
def schedule(alpha,w,compiler,roots,frames,method,n,m):
 t=time.monotonic(); rows=[[] for x in roots];calls=unique=0
 if method=='neural':
  A=list(itertools.permutations(range(8),2))
  mats=np.stack([orient(x,k,p) for x in roots for k,p in frames[:n]])
  seq,status,calls,unique=alpha.greedy(w['pi'],mats,A)
  for i,x in enumerate(roots):
   for j,(k,p) in enumerate(frames[:n]):
    ij=i*n+j;raw=unframe([A[a] for a in seq[ij]],k,p,8)
    good=status[ij]=='solved'
    if good:verify(x,raw)
    rows[i].append(dict(frame=j,path=raw,status=status[ij],length=len(raw) if good else 100))
 else:
  for i,x in enumerate(roots):
   for j,(k,p) in enumerate(frames[:n]):
    z=orient(x,k,p);raw=unframe([(g.target,g.control) for g in Mat2(z.tolist()).to_cnots(optimize=False)],k,p,8);verify(x,raw)
    rows[i].append(dict(frame=j,path=raw,status='solved',length=len(raw)))
 generated=time.monotonic();winners=[];compcalls=0
 for i,(x,g) in enumerate(zip(roots,rows)):
  good=sorted([d for d in g if d['status']=='solved'],key=lambda r:(r['length'],r['frame']))
  for d in good[:m]:
   d['compiled']=compiler.compile(d['path'],8,41817+i*50+d['frame']);verify(x,d['compiled']);compcalls+=1
  winners.append(min((len(d['compiled']) for d in good[:m]),default=100))
 done=time.monotonic()
 return dict(method=method,n=n,m=m,seconds=done-t,generation=generated-t,finish=done-generated,calls=calls,unique_calls=unique,compile_calls=compcalls,failed=sum(r['status']!='solved' for g in rows for r in g),quality=float(np.mean(winners)),winners=winners,rows=rows)
def key(r):return f"{r['method']}-{r['n']}-{r['m']}"
def core(r):return {k:v for k,v in r.items() if k!='rows'}
def main():
 start=time.monotonic();cal,test,exclusions=matrices();np.savez_compressed(H/'matrices.npz',cal=cal,test=test)
 framepath=E/'alphacnot_deep_20261203/larger/8-summary.json';frames=read(framepath)['coords'][1:]
 alpha=loadmod('alpha_schedule',E/'alphacnot_deep_20261203/larger/run.py'); cp=alpha.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl';w,meta=alpha.base.read_checkpoint(cp,8);assert meta['sha']=='0941c3a628670052c86153906c75f21bf1f8c65656c64a76a6d1029320d6a082';alpha.base.forward(w['pi'],np.zeros((32,64),'f'))
 # Same source and compiler flags as prior, unique executable path avoids conflict with other agents.
 class MyCompiler(Compiler):
  def __init__(self):
   import subprocess
   source=E/'consequence_circuit/windows.cpp';self.exe=H/'compiler.local'
   tt=time.monotonic();subprocess.run(['c++','-std=c++17','-O3','-DLOCAL_WIDTH=5',str(source),'-o',str(self.exe)],check=True);self.build=time.monotonic()-tt
   tt=time.monotonic();self.proc=subprocess.Popen([str(self.exe),'--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True);assert self.proc.stdout.readline().strip()=='READY';self.startup=time.monotonic()-tt
 c=MyCompiler();setup=time.monotonic()-start
 cfg=[(p,n,m) for p in ('pyzx','neural') for n in (4,8,16,32,50) for m in sorted({1,min(4,n),min(8,n),n})]
 rng=np.random.default_rng(903019);order=rng.permutation(len(cfg));cr=[]
 for ix in order:
  p,n,m=cfg[ix];r=schedule(alpha,w,c,cal,frames,p,n,m);cr.append(r);print('cal',key(r),r['quality'],round(r['seconds'],3),flush=True)
 anchors=[('pyzx',50,8),('neural',8,8)]
 for rep in range(2):
  for p,n,m in anchors[::(-1 if rep else 1)]:
   r=schedule(alpha,w,c,cal,frames,p,n,m);cr.append(r);print('cal repeat',key(r),r['quality'],round(r['seconds'],3),flush=True)
 groups=defaultdict(list)
 for r in cr:groups[key(r)].append(r)
 agg=[]
 for k,vals in groups.items():
  assert all(r['winners']==vals[0]['winners'] for r in vals)
  d=core(vals[0]);d['seconds']=float(np.median([r['seconds'] for r in vals]));agg.append(d)
 ref=next(x for x in agg if key(x)=='pyzx-50-8')['seconds']
 choices=[]
 for scale in (.5,1,2):
  budget=ref*scale
  z=[x for x in agg if x['seconds']<=budget*.9]
  def choose(q):return key(min(q,key=lambda x:(x['quality'],x['seconds'],key(x)))) if q else None
  choices.append(dict(scale=scale,budget=budget,joint=choose(z),restricted=choose([x for x in z if x['m']==1 or x['m']==x['n']]),pyzx=choose([x for x in z if x['method']=='pyzx'])))
 lock=dict(choices=choices,calibration=[core(r) for r in cr],aggregate=agg,setup=setup,compiler_build=c.build,compiler_startup=c.startup,checkpoint=meta['sha'],exclusions=exclusions,frame_sha=sha(framepath),matrix_sha=sha(H/'matrices.npz'))
 (H/'LOCK.json').write_text(json.dumps(lock,indent=2)+'\n');save(H/'calibration.json.gz',cr)
 print('LOCK',choices,flush=True)
 methods=sorted({x[k] for x in choices for k in ('joint','restricted','pyzx') if x[k]}|{'pyzx-50-8','neural-8-8'})
 alltests=[]
 for panel,roots in enumerate(test):
  for k in list(np.array(methods)[rng.permutation(len(methods))]):
   p,n,m=k.split('-');r=schedule(alpha,w,c,roots,frames,p,int(n),int(m));r['panel']=panel;alltests.append(r);print('test',panel,k,r['quality'],round(r['seconds'],3),flush=True)
 save(H/'test.json.gz',alltests);c.proc.stdin.close();assert c.proc.wait()==0
 (H/'summary.json').write_text(json.dumps(dict(lock_sha=sha(H/'LOCK.json'),tests=[core(r) for r in alltests]),indent=2)+'\n')
if __name__=='__main__':main()
