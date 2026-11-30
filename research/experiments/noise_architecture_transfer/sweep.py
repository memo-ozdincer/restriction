import os,subprocess,sys,concurrent.futures,itertools
from pathlib import Path
def job(j):
 d,k,s,m=j
 out=Path('results')/f'{d}-{k}-{s}-{m}.json'
 if out.exists():return
 subprocess.run([sys.executable,'run.py','--domain',d,'--kind',k,'--seed',str(s),'--mode',m,'--out',str(out)],check=True)
if __name__=='__main__':
 Path('results').mkdir(exist_ok=True)
 jobs=list(itertools.product(['nand','mixed_min_rps'],['tanh','gru','lstm','sign'],range(221,227),['fixed','noise30','ce','ce_noise']))
 with concurrent.futures.ThreadPoolExecutor(max_workers=int(os.getenv('WORKERS','96'))) as e:list(e.map(job,jobs))
