import concurrent.futures,subprocess,sys
from pathlib import Path
banks=['adder-64-prefix','adder-64-ripple','multiplier-8','dag-10000','adder-1024-prefix']
def run(j):
 bank,p=j;out=Path('results')/f'{bank}--{p.name}'
 subprocess.run([sys.executable,'timing.py','--policy',str(p),'--bank',bank,'--out',str(out)],check=True)
if __name__=='__main__':
 Path('results').mkdir(exist_ok=True);ps=sorted(Path('policies').glob('*.json'));assert len(ps)==32
 with concurrent.futures.ThreadPoolExecutor(max_workers=96) as e:list(e.map(run,[(bank,p) for bank in banks for p in ps]))
