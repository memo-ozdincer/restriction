import sys,json,gzip,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'paper2_relational_trace_20261203'))
from suffix_reset import run,verify
def f(sc):
 s,c=sc;r=run(s,2,2,c)
 if r['candidate']:r['proof']=verify(r)
 with gzip.open(P/f'k2-positive-{s}-{c}.json.gz','wt') as out:json.dump(r,out)
 print(sc,r.get('proof',r['candidate']),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as p:list(p.map(f,[(1,0),(1,1),(2,0),(2,1)]))
