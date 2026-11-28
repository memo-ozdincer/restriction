import json,os,subprocess,sys,math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
cpus=sorted(os.sched_getaffinity(0))
tasks=[]
for t in (25,75,125):
    p=Path(f"../branch{t}")
    n=len(json.loads((p/"panel.json").read_text())["records"])
    stride=math.ceil(n/5)
    for i in range(0,n,stride):tasks.append((t,p,i,min(n,i+stride)))
def shard(args):
    k,(t,p,i,j)=args;cores=cpus[k::len(tasks)]
    with (p/f"worker_{i}_{j}.log").open("w") as f:
        cmd=["taskset","-c",",".join(map(str,cores)),sys.executable,"../run.py","--out",str(p),"--weights","../results/params.msgpack","--start",str(i),"--end",str(j),"--batch","4","--horizon",str(150-t)]
        subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
with ThreadPoolExecutor(max_workers=len(tasks)) as pool:list(pool.map(shard,list(enumerate(tasks))))
print("all branch rollout shards done",len(tasks),flush=True)
