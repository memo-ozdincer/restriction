import baseline as b
import phase as p
import numpy as np
import argparse, copy, hashlib, time, json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp

def worker(arg):
    seed, out, pre, post = arg
    t=time.monotonic()
    pol=b.Policy(seed); ar=b.Reservoir()
    common,logs=b.phase(pol,ar,seed,0,pre,'ordinary')
    fork=pol.digest()
    pol.save(out/f'seed{seed}-common.npz')
    middle=b.evaluate([pol],b.BANK,64,64,seed+555)
    results=dict(seed=seed,fork=fork,common=common,common_log=logs,middle=middle,arms={})
    for arm in ('ordinary','projected'):
        q=copy.deepcopy(pol); a=copy.deepcopy(ar)
        assert q.digest()==fork
        started=time.monotonic()
        if arm=='ordinary':
            totals,log=b.phase(q,a,seed,pre,pre+post,'ordinary')
        else:
            totals,log=p.phase_projected(q,a,seed,pre,pre+post,'ordinary')
        elapsed=time.monotonic()-started
        q.save(out/f'seed{seed}-{arm}.npz')
        rows=b.evaluate([q],b.BANK,256,64,seed+888,keep=True)
        results['arms'][arm]=dict(totals=totals,log=log,evaluation=rows,elapsed=elapsed,fork=fork,final_digest=q.digest())
        (out/f'seed{seed}.json').write_text(json.dumps(results,indent=2))
    return seed,time.monotonic()-t

def setup():
    b.CAP=11;b.ST,b.T,b.L=b.graph(11);b.BANK,b.D,b.LOW=b.make_bank(b.ST,b.T,b.L,11);b.F=b.encode(b.ST)
    for key in ('CAP','ST','T','L','BANK','D','LOW','F'):
        setattr(p,key,getattr(b,key))
    return hashlib.sha256(b.T.tobytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--pre',type=int,default=600);ap.add_argument('--post',type=int,default=900);ap.add_argument('--seeds',nargs='+',type=int,default=[42,43,44,45]);ap.add_argument('--workers',type=int,default=4);args=ap.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    digest=setup()
    (args.out/'metadata.json').write_text(json.dumps(dict(graph_sha256=digest,size=len(b.ST),bank=b.BANK,pre=args.pre,post=args.post,seeds=args.seeds),indent=2))
    jobs=[(s,args.out,args.pre,args.post) for s in args.seeds]
    with ProcessPoolExecutor(args.workers,mp_context=mp.get_context('fork')) as ex:
        for row in ex.map(worker,jobs):print('done',row,flush=True)

if __name__=='__main__':main()
