import collections,itertools,json,subprocess,time,sys,multiprocessing,os
from pathlib import Path
base=Path(__file__).resolve().parent

def solve_clique(words,need,cap):
    compatible=[0]*len(words)
    for i,w in enumerate(words):
        for j,v in enumerate(words[:i]):
            if (w&v).bit_count()<=2:
                compatible[i]|=1<<j;compatible[j]|=1<<i
    nodes=0;found=None
    def dfs(available,depth,path):
        nonlocal nodes,found
        nodes+=1
        if nodes>cap:return None
        order=[];bounds=[];left=available;color=0
        while left:
            color+=1
            chain=left
            while chain:
                v=chain&-chain;j=v.bit_length()-1
                left^=v;chain&=~(v|compatible[j])
                order.append(j);bounds.append(color)
        for j,upper in zip(reversed(order),reversed(bounds)):
            if upper<depth:break
            if depth==1:
                found=[*path,j];return True
            rest=available & compatible[j]
            if rest.bit_count()>=depth-1:
                res=dfs(rest,depth-1,(*path,j))
                if res is not False:return res
            available^=1<<j
        return False
    answer=dfs((1<<len(words))-1,need,())
    return answer,nodes,[words[i] for i in found] if found else []
def init(fixed,need):
    global pools,core,target
    core=fixed;target=need
    text=' '.join(map(str,core))
    raw=subprocess.check_output(['/tmp/rrl-code-pool'],input=text.encode()).splitlines()
    pools=collections.defaultdict(list)
    for line in raw:
        w,*blocked=map(int,line.split())
        pools[tuple(blocked)].append(w)
def job(d):
    members=[v for i in range(len(d)+1) for sub in itertools.combinations(d,i) for v in pools[sub]]
    answer,nodes,hit=solve_clique(members,target+len(d),200000)
    if hit:
        witness=hit+[v for i,v in enumerate(core) if i not in d]
        assert len(witness)==160 and all((u^v).bit_count()>=8 for u,v in itertools.combinations(witness,2))
    else:witness=[]
    return (d,len(members),answer,nodes,witness)
if __name__=='__main__':
    import gzip
    ref=[int(x,16) for x in (base.parent/'open_code_departure/published31.txt').read_text().splitlines()[1:]] if not os.environ.get('PACKING_SOURCE') else [int(x,16) for x in Path(os.environ['PACKING_SOURCE']).read_text().splitlines()[1:]]
    root=json.loads((base/'invariants.jsonl').open().readline())
    mobile=set(root['steps'][-1]['mobile']);fixed=[w for i,w in enumerate(ref) if i not in mobile]
    init(fixed,len(mobile)+1)
    tasks=[t for k in [0,1,2] for t in itertools.combinations(range(len(fixed)),k)]
    start=time.monotonic()
    with gzip.open('release.jsonl.gz','wt') as f,multiprocessing.get_context('fork').Pool(int(os.environ.get('SLURM_CPUS_PER_TASK',3))) as p:
        for i,r in enumerate(p.imap_unordered(job,tasks,chunksize=6)):
            f.write(json.dumps(r,separators=(',',':'))+'\n')
            if (i+1)%1000==0:print(i+1,time.monotonic()-start,flush=True)
