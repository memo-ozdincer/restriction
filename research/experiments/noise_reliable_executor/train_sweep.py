import concurrent.futures,subprocess,sys,os
from pathlib import Path
def one(j):
 s,w,m=j;p=Path('training')/f'{s}-{w}-{m}.json'
 if p.exists():return
 subprocess.run([sys.executable,'trainer.py','--domain','nand','--seed',str(s),'--mode',m,'--width',str(w),'--out',str(p)],check=True)
if __name__=='__main__':
 Path('training').mkdir(exist_ok=True)
 jobs=[(s,w,m) for s in range(100,120) for w in (2,4) for m in ('fixed','noise30','ce','ce_noise')]
 with concurrent.futures.ThreadPoolExecutor(max_workers=int(os.environ.get('WORKERS','160'))) as e:list(e.map(one,jobs))
