"""Exact finite-graph hitting probability; offline, never used by trainer."""
import argparse,json,hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import train
r=train.r

def dp(p,temperature):
    N=len(r.ST)
    mat=np.concatenate([train.probs(p,np.arange(i,min(i+8192,N)),np.full(min(i+8192,N)-i,temperature,np.float32)) for i in range(0,N,8192)]).astype(np.float64)
    mat/=mat.sum(1,keepdims=True)
    tr=r.T.copy();tr[tr<0]=N;goals=np.flatnonzero(r.L==2);low=np.flatnonzero(r.LOW>=0)
    v=np.zeros(N+1);e=np.zeros(N+1);v[goals]=1;e[low]=1
    for _ in range(64):
        v[:N]=(mat*v[tr]).sum(1);v[goals]=1
        e[:N]=(mat*e[tr]).sum(1);e[low]=1
    assert np.all((v>=0)&(v<=1+1e-10))
    out=[]
    for t in r.BANK:
        if t['split']!='test':continue
        i=t['root'];out.append(dict(root=i,label=t['label'],success=float(v[i]),entry=float(e[i]),conditional=float(v[i]/e[i]) if e[i]>0 else 0))
    return out

def job(args):
    seed,arm,path,temperature,stage=args
    p=r.Policy(seed)
    with np.load(path) as z:p.w=[z[f'w{i}'] for i in range(4)]
    return dict(seed=seed,arm=arm,stage=stage,temperature=temperature,rows=dp(p,temperature))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--historical',type=Path,required=True);ap.add_argument('--workers',type=int,default=8)
    a=ap.parse_args();train.init_graph()
    b=json.loads((a.out/'bank.json').read_text());assert hashlib.sha256(r.T.tobytes()).hexdigest()==b['transition_sha256']
    jobs=[]
    for seed in (42,43,44,45):
        for t in (1,2,4):jobs.append((seed,'ordinary',a.historical/f'seed{seed}-ordinary.npz',t,'historical'))
        for arm in ('ordinary','constant','episode','step'):
            for stage,suffix in [('switch','-switch'),('final','')]:
                jobs.append((seed,arm,a.out/f'seed{seed}-{arm}{suffix}.npz',1,stage))
    import multiprocessing as mp
    with ProcessPoolExecutor(a.workers,mp_context=mp.get_context('fork')) as p:res=list(p.map(job,jobs))
    (a.out/'dp_audit.json').write_text(json.dumps(res,indent=2))
    print('DP DONE',len(res),flush=True)
if __name__=='__main__':main()
