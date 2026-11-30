import concurrent.futures,subprocess,sys
from pathlib import Path
CORE=('nand','minimax','sets','rps','tropical');EXT=('minmax8','minmax16','setext','setext16','relation');MODE=('fixed','noise30','ce','ce_noise')
def one(j):
 d,s,m,w,u=j;p=Path('results')/f'{d}-{s}-{m}-h{w}-u{int(u)}.json'
 if p.exists():return
 cmd=[sys.executable,'run.py','--domain',d,'--seed',str(s),'--mode',m,'--width',str(w),'--out',str(p)]+(['--untied'] if u else [])
 subprocess.run(cmd,check=True)
if __name__=='__main__':
 Path('results').mkdir(exist_ok=True)
 jobs=[(d,s,m,w,False) for w in (2,4,8,16,32) for s in (42,43,44) for m in MODE for d in CORE]
 jobs += [(d,s,m,16,True) for s in (42,43) for m in MODE for d in ('nand','minimax','rps')]
 jobs += [(d,s,'noise10',16,False) for s in (42,43,44) for d in CORE]
 jobs += [(d,s,m,32,False) for s in (42,43,44) for m in MODE for d in EXT]
 with concurrent.futures.ThreadPoolExecutor(max_workers=128) as e:list(e.map(one,jobs))
