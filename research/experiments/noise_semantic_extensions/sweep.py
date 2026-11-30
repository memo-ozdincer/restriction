import concurrent.futures,subprocess,sys
from pathlib import Path
import run
def one(j):
 i,p=j;o=Path('results')/f'{i:02d}-{p.stem}.json'
 subprocess.run([sys.executable,'run.py','--spec',str(i),'--policy',str(p),'--out',str(o)],check=True)
if __name__=='__main__':
 Path('results').mkdir(exist_ok=True)
 jobs=[(i,p) for i,(kind,n) in enumerate(run.SPECS) for p in sorted(Path('policies').glob(('sets' if kind=='flow' else 'minimax')+'-*.json'))]
 assert len(jobs)==84
 with concurrent.futures.ThreadPoolExecutor(max_workers=84) as e:list(e.map(one,jobs))
