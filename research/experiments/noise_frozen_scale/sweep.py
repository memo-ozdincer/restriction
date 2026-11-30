import concurrent.futures,sys,subprocess
from pathlib import Path
import run
def one(job):
 i,p=job;o=Path('results')/f'{i:02d}-{p.stem}.json'
 if not o.exists():subprocess.run([sys.executable,'run.py','--spec',str(i),'--policy',str(p),'--out',str(o)],check=True)
if __name__=='__main__':
 Path('results').mkdir(exist_ok=True);ps=sorted(Path('policies').glob('*.json'));assert len(ps)==8
 with concurrent.futures.ThreadPoolExecutor(max_workers=96) as e:list(e.map(one,[(i,p) for i in range(len(run.SPECS)) for p in ps]))
