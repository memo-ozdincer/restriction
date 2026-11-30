import concurrent.futures,subprocess,sys
from pathlib import Path
def job(p):
 o=Path('results')/p.name
 if o.exists():return
 subprocess.run([sys.executable,'long_run.py','--policy',str(p),'--out',str(o)],check=True)
if __name__=='__main__':
 Path('results').mkdir(exist_ok=True);ps=sorted(Path('policies').glob('*.json'));assert len(ps)==240
 with concurrent.futures.ThreadPoolExecutor(max_workers=96) as e:list(e.map(job,ps))
