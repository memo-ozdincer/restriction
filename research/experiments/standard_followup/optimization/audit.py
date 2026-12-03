"""Complete single-kick landscapes around previously unseen initial tours."""
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import subprocess
import sys
import time
import numpy as np

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / 'standard_discovery_20261203/combinatorial'
sys.path.insert(0, str(ARCHIVE))
import tsplib_transfer as env

def prob(logits):
    w = np.exp(logits.astype(float) - max(logits))
    return w / w.sum()

def entropy(p):
    return -np.dot(p, np.log(np.maximum(p, 1e-300)))

def entropy_control(gain, target):
    low, high = 0., 1.
    while entropy(prob(gain * high)) > target and high < 1e6:
        high *= 2
    for _ in range(60):
        mid = (low + high) / 2
        if entropy(prob(gain * mid)) > target:
            low = mid
        else:
            high = mid
    return prob(gain * high)

def run(name, binary, weights, count=4):
    env.P = HERE if (HERE/f'{name}.tsp').exists() else ARCHIVE
    coords,d,orig = env.load(name)
    n=len(d)
    rng=np.random.default_rng(187411+n)
    m=env.moves(n)
    z=[]
    for draw in range(count):
        root,_=env.repair(d,rng.permutation(n),m)
        base=env.cost(d,root)
        inp=' '.join(map(str,[n,*d.flat,*root]))
        text=subprocess.run([binary],input=inp,capture_output=True,text=True,check=True).stdout
        records=[list(map(int,line.split())) for line in text.splitlines()]
        assert np.array_equal(np.asarray([r[:2] for r in records]),m)
        raw=np.array([r[2] for r in records])-base
        value=np.array([r[-1] for r in records])
        assert min(raw)>=0
        feature=env.TSP.features(coords,d,m,root[None,:])[0]
        assert np.allclose(-feature[:,12]*(d[root,np.roll(root,-1)].mean()+1e-6),raw,atol=.01)
        p=prob(feature@weights)
        costs,ids=np.unique(raw,return_inverse=True)
        same=np.bincount(ids,p)[ids]/np.bincount(ids)[ids]
        arms=dict(native=p,gain10=prob(10*feature[:,12]),gainlearned=prob(weights[12]*feature[:,12]),
                  entropy=entropy_control(feature[:,12],entropy(p)),within_gain=same,
                  uniform=np.full(len(m),1/len(m)))
        win=value<base
        metrics={}
        for k,q in arms.items():
            mass=float(q@win)
            metrics[k]=dict(mass=mass,access16=1-(1-mass)**16,gain=float(q@np.maximum(0,base-value)))
        excess=(p-same)*np.maximum(0,base-value)
        witness=int(np.argmax(abs(excess)))
        i,j=m[witness]
        candidate=root.copy()
        candidate[i+1:j+1]=candidate[i+1:j+1][::-1]
        terminal,_=env.repair(d,candidate,m)
        assert env.cost(d,terminal)==value[witness]
        z.append(dict(draw=draw,base=base,root=root.tolist(),win=int(win.sum()),metrics=metrics,
                      witness=dict(index=witness,endpoints=root[[i,(i+1)%n,j,(j+1)%n]].tolist(),
                                   probs=[p[witness],same[witness]],basin=terminal.tolist()),
                      records=records,learned_p=p.tolist()))
    return dict(name=name,sha256=hashlib.sha256((env.P/f'{name}.tsp').read_bytes()).hexdigest(),rows=z)

def main():
    a=argparse.ArgumentParser()
    a.add_argument('binary')
    args=a.parse_args()
    start=time.monotonic()
    wp=HERE.parents[1]/'exposure_cpu_launch/results/common-results/tsp-root-44.json'
    weights=np.array(json.loads(wp.read_text())['weights'],dtype='f')
    results=[run(name,args.binary,weights) for name in ['eil51','berlin52','st70','pr76','kroA100']]
    meta=dict(seconds=time.monotonic()-start,source_sha256=hashlib.sha256(wp.read_bytes()).hexdigest(),results=results)
    with gzip.GzipFile(HERE/'raw.json.gz','wb',mtime=0) as f:
        f.write(json.dumps(meta,separators=(',',':')).encode())
    for row in results:
        print(row['name'],[(k,round(np.mean([s['metrics'][k]['mass'] for s in row['rows']]),4)) for k in row['rows'][0]['metrics']])
if __name__=='__main__':
    main()
