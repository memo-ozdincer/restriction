"""Exact frozen Markov recurrence on the full certified native barrier bank."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import argparse, hashlib, json, sys, time
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.sparse import csr_matrix
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'ac_barriers'))
import run as b

def setup():
    b.CAP=11;b.ST,b.T,b.L=b.graph(b.CAP)
    b.BANK,b.D,b.LOW=b.make_bank(b.ST,b.T,b.L,b.CAP);b.F=b.encode(b.ST)
    expected=json.loads((ROOT/'ac_barriers/results/bank.json').read_text())
    assert hashlib.sha256(b.T.tobytes()).hexdigest()==expected['transition_sha256']
    assert b.BANK==expected['tasks']
    ct={b.canon(b.ST[t['root']]):t for t in b.BANK if t['label']=='barrier'}
    global IDS, META, IX, ROW, COL, GOAL, LOW
    IDS=np.flatnonzero((b.L==10)&(b.LOW<0))
    assert len(IDS)==400
    META=[]
    for i in IDS:
        t=ct[b.canon(b.ST[i])]
        META.append(dict(root=int(i),pair=t['pair'],split=t['split'],representative=int(i)==t['root'],words=[w.decode() for w in b.ST[i]]))
    IX=np.flatnonzero(b.T.ravel()>=0); ROW=IX//b.A; COL=b.T.ravel()[IX]
    GOAL=b.L==2;LOW=b.LOW>=0
    return expected['transition_sha256']

def job(item):
    label,seed,path=item
    p=b.Policy(seed)
    with np.load(path) as z:p.w=[z[f'w{i}'] for i in range(4)]
    n=len(b.ST)
    probs=np.concatenate([p.probs(np.arange(i,min(i+8192,n))) for i in range(0,n,8192)],axis=0).astype(np.float64)
    probs/=probs.sum(1,keepdims=True)
    m=csr_matrix((probs.ravel()[IX],(ROW,COL)),shape=(n,n))
    v=GOAL.astype(float);e=LOW.astype(float)
    for _ in range(64):
        v=m@v;v[GOAL]=1
        e=m@e;e[LOW]=1
    assert np.all(e+1e-12>=v)
    res=dict(arm=label,seed=seed,sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),rows=[dict(**r,win=float(v[i]),entry=float(e[i]),conditional=float(v[i]/max(e[i],1e-300))) for r,i in zip(META,IDS)])
    print(label,seed,'done',flush=True)
    return res

def main():
    a=argparse.ArgumentParser();a.add_argument('--out',type=Path,required=True);a.add_argument('--workers',type=int,default=6);a.add_argument('--manifest',type=Path,required=True);args=a.parse_args()
    graph=setup();tasks=json.loads(args.manifest.read_text())
    import multiprocessing as mp
    start=time.monotonic()
    with ProcessPoolExecutor(args.workers,mp_context=mp.get_context('fork')) as pool: res=list(pool.map(job,tasks))
    args.out.write_text(json.dumps(dict(graph_sha256=graph,seconds=time.monotonic()-start,results=res),separators=(',',':')))
if __name__=='__main__':main()
