import concurrent.futures,subprocess,sys
from pathlib import Path
import run
def one(job):
 key,mode,args=job;p=Path('results')/(key+'-'+mode+'.json')
 subprocess.run([sys.executable,'run.py','--mode',mode,'--out',str(p)]+args,check=True)
if __name__=='__main__':
 Path('results').mkdir(exist_ok=True)
 jobs=[('table-'+p.stem,m,['--old',str(p)]) for p in sorted(Path('old').glob('*.json')) for m in ('rademacher','quant25','quant50','bottleneck','horizon')]
 jobs += [(d+'-'+str(s),m,['--domain',d,'--seed',str(s)]) for d in ('nand','rps','minimax','minrps') for s in (42,43,44) for m in run.MODES]
 assert len(jobs)==203,len(jobs)
 with concurrent.futures.ThreadPoolExecutor(max_workers=144) as e:list(e.map(one,jobs))
