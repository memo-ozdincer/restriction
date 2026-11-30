import concurrent.futures,subprocess,sys,os
from pathlib import Path
def one(p):
 o=Path('results')/p.name
 if o.exists():return
 subprocess.run([sys.executable,'battery.py','--policy',str(p),'--out',str(o),'--batch','128'],check=True)
if __name__=='__main__':
 Path('results').mkdir(exist_ok=True)
 ps=sorted(Path('training').glob('*.json'));assert len(ps)==160
 with concurrent.futures.ThreadPoolExecutor(max_workers=int(os.environ.get('WORKERS','160'))) as e:list(e.map(one,ps))
