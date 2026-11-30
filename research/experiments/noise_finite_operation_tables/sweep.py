import concurrent.futures,os,subprocess,sys
from pathlib import Path
def run(a):
 i,s,m,w=a;p=Path('results')/f'{i:03d}-{s}-{m}-h{w}.json'
 if p.exists():return
 subprocess.run([sys.executable,'run.py','--table',str(i),'--seed',str(s),'--mode',m,'--width',str(w),'--out',str(p)],check=True)
if __name__=='__main__':
 Path('results').mkdir(exist_ok=True)
 # Interleave cardinalities and modes, rather than complete low cardinalities first.
 jobs=[(i,s,m,16) for s in (42,43) for m in ('rl','rl_noise','ce','ce_noise') for j in range(18) for i in range(j,108,18)]
 with concurrent.futures.ThreadPoolExecutor(max_workers=int(os.environ.get('WORKERS','160'))) as ex:list(ex.map(run,jobs))
