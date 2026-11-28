"""Run independent frozen rollout shards on one CPU node."""
import json,os,subprocess,sys,math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
p=Path(os.environ.get("AC_TRANSPORT_RESULTS","../results"))
n=len(json.loads((p/"panel.json").read_text())["records"])
cpus=sorted(os.sched_getaffinity(0)); workers=min(16,len(cpus)//8,n)
stride=math.ceil(n/workers)
ranges=[(i,min(n,i+stride)) for i in range(0,n,stride)]
def shard(args):
    k,i,j=args
    cores=cpus[k::len(ranges)]
    with (p/f"worker_{i}_{j}.log").open("w") as f:
        cmd=["taskset","-c",",".join(map(str,cores)),sys.executable,"../run.py","--out",str(p),"--weights",str(p/"params.msgpack"),"--start",str(i),"--end",str(j),"--batch","4"]
        subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
with ThreadPoolExecutor(max_workers=len(ranges)) as pool:
    list(pool.map(shard,[(k,i,j) for k,(i,j) in enumerate(ranges)]))
print("all rollout shards done",len(ranges),flush=True)
if os.environ.get("AC_TRANSPORT_SKIP_SUFFIX")!="1":subprocess.run([sys.executable,"../audit.py","--out",str(p)],check=True)
