import gzip,itertools,json,multiprocessing,os,random
import recolor
from pathlib import Path
def work(group):
    r=recolor.test(group)
    return [r['group'],round(r['seconds'],6),[[s['h'],s['res'],s['candidates'],s.get('stats',{}).get('conflicts',0),*([s['witness']] if s['res']==1 else [])] for s in r['rows']]]
def study():
    rng=random.Random(159641)
    larger=[]
    for n in (7,8,9):
        seen=set()
        while len(seen)<12:
            g=tuple(sorted(rng.sample(range(31),n)))
            if g not in seen:seen.add(g);larger.append(g)
    groups=larger+list(itertools.combinations(range(31),4))
    for k in range(6):recolor.candidates(k)
    with multiprocessing.get_context('fork').Pool(int(os.environ.get('SLURM_CPUS_PER_TASK','3'))) as p,gzip.open('boundary.jsonl.gz','wt') as f:
        for i,r in enumerate(p.imap_unordered(work,groups,chunksize=1)):
            f.write(json.dumps(r,separators=(',',':'))+'\n')
            if not (i+1)%1000:print(i+1,flush=True)
if __name__=='__main__':study()
