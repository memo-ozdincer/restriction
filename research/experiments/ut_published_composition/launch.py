"""One node, separate affinity sets, no concurrent BLAS oversubscription."""
import json,os,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent
cpus=sorted(os.sched_getaffinity(0));n=24
assert len(cpus)>=4*n
print('allocated',len(cpus),'cpus, per process',n,flush=True)
out=root/'results';out.mkdir(exist_ok=False)
def run(mode,slot,steps=100):
    group=cpus[slot*n:(slot+1)*n]
    env={**os.environ,'UT_THREADS':str(n),'OMP_NUM_THREADS':str(n),'MKL_NUM_THREADS':str(n),'OPENBLAS_NUM_THREADS':'1'}
    log=(out/f'{mode}.txt').open('w')
    args=['taskset','-c',','.join(map(str,group)),sys.executable,str(root/'run.py'),'--mode',mode,'--steps',str(steps),'--out',str(out/f'{mode}.json')]
    return subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,env=env)
p=run('smoke',0)
assert p.wait()==0, 'smoke error'
smoke=json.loads((out/'smoke.json').read_text())
if not smoke['qualifies']:
    print('compatibility/native gate failed; no continuation',flush=True);sys.exit(2)
steps=smoke['steps']
jobs=[(mode,run(mode,slot,steps)) for slot,mode in enumerate(('frozen','fixed','noise10','noise30'))]
failed=[]
for mode,p in jobs:
    rc=p.wait();print('mode',mode,'exit',rc,flush=True)
    if rc:failed.append((mode,rc))
assert not failed,failed
