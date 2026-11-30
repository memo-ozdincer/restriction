"""Independent direct-transition recurrence checking all saved final policy rows."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
P=Path(__file__).resolve().parent;SRC=P.parent/'revival_ac'
sys.path.insert(0,str(SRC))
import train as b
def worker(seed):
    d=json.loads((P/'timing_results'/f'seed{seed}.json').read_text());src=json.loads((SRC/'results'/f'seed{seed}.json').read_text())
    assert d['fork']==src['fork']
    rows=json.loads((SRC/'results'/f'fixed_bank_seed{seed}.json').read_text())['rows']
    n=len(b.ST);T=np.where(b.T>=0,b.T,n);goal=b.L==2;ids=np.where(goal)[0]
    for arm,x in d['arms'].items():
        p=b.Policy(seed)
        with np.load(P/'timing_results'/f'seed{seed}-{arm}-block3.npz') as z:p.w=[z[f'w{i}'] for i in range(4)]
        pp=np.vstack([p.probs(np.arange(i,min(i+8192,n))) for i in range(0,n,8192)]).astype(float);pp/=pp.sum(1,keepdims=True)
        v=np.r_[goal.astype(float),0.];qs=np.zeros(len(rows))
        for h in range(1,65):
            v[:n]=(pp*v[T]).sum(1);v[ids]=1.
            for i,r in enumerate(rows):
                if 64-r['depth']==h:qs[i]=v[r['state']]
        actual=x[-1]['eval'];diff=max(np.max(np.abs(qs-np.array(actual['q']))),max(abs(v[r['root']]-r['q']) for r in actual['root']))
        assert diff<1e-5,(seed,arm,diff)
        print(seed,arm,'max_diff',diff,flush=True)
def main():
    b.CAP=11;b.ST,b.T,b.L=b.graph(11);b.BANK,b.D,b.LOW=b.make_bank(b.ST,b.T,b.L,11);b.F=b.encode(b.ST)
    import multiprocessing as mp
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:list(ex.map(worker,range(42,46)))
if __name__=='__main__':main()
