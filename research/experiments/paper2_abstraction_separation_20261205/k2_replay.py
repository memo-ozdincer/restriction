import sys,gzip,json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'paper2_relational_trace_20261203'))
from suffix_reset import verify
def f(sc):
 s,c=sc;p=P/f'k2-positive-{s}-{c}.json.gz';r=json.load(gzip.open(p,'rt'));q=verify(r)
 assert q==r['proof'] and q['proved'];return dict(stream=s,carry=c,proof=q)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool:out=list(pool.map(f,[(1,0),(1,1),(2,0),(2,1)]))
 (P/'k2_replay.json').write_text(json.dumps(out,indent=2)+'\n');print(out,flush=True)
