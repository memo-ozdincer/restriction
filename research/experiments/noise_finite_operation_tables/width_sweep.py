import concurrent.futures,subprocess,sys
from pathlib import Path
import run
def one(j):
 i,s,m,w=j;p=Path('results')/f'{i:03d}-{s}-{m}-h{w}.json'
 subprocess.run([sys.executable,'run.py','--table',str(i),'--seed',str(s),'--mode',m,'--width',str(w),'--out',str(p)],check=True)
if __name__=='__main__':
 Path('results').mkdir(exist_ok=True);jobs=[(base+j,s,m,w) for base in (54,72,90) for j in (0,5,10,15) for s in (42,43) for m in run.MODES for w in (32,64)]
 with concurrent.futures.ThreadPoolExecutor(max_workers=96) as e:list(e.map(one,jobs))
