import argparse, gzip, hashlib, itertools, json, os, pathlib, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from types import SimpleNamespace
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent))
from train import Policy, Evaluator
from environment import prufer_to_edges, edges_to_prufer, tree_id
from local_search import optimize

N=56; BUDGET=262144
def specifications():
    for target,score,seed in itertools.product((27,28),('raw','normalized','binary'),(42,43)):
        yield (None,target,score,seed,'uniform')
        for source,kind in itertools.product((27,28),('original','shuffle','relabel')):
            yield (source,target,score,seed,kind)
def transform(code,kind,rng):
    if kind=='shuffle': return rng.permutation(code)
    if kind=='relabel':
        p=rng.permutation(N)
        return np.asarray(edges_to_prufer(N,[(int(p[a]),int(p[b])) for a,b in prufer_to_edges(code,N)]))
    return code.copy()
def test_transform():
    r=np.random.default_rng(73); c=r.integers(N,size=N-2)
    assert np.array_equal(np.sort(c),np.sort(transform(c,'shuffle',r)))
    assert tree_id(N,prufer_to_edges(c,N))==tree_id(N,prufer_to_edges(transform(c,'relabel',r),N))
def run(spec):
    source,target,score,seed,kind=spec
    key=f'{source}-{target}-{score}-{seed}-{kind}'
    started=time.monotonic(); rng=np.random.default_rng(seed+10000); trng=np.random.default_rng(seed+20000)
    path=None; digest=None; policy=Policy(N)
    if source is not None:
        path=pathlib.Path('inputs')/f'i56-{source}-raw-single-cem-{seed}.json.gz'
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        with gzip.open(path,'rt') as f:d=json.load(f)
        assert d['config']['n']==N and d['config']['index']==source
        policy.params=[np.asarray(x) for x in d['policy']['params']]
    ev=Evaluator(SimpleNamespace(n=N,family='independence',index=target,required=1,score=score))
    episodes=ends=initial=0; alphas=[]; init_scores=[]; final_ids=set(); success_ids=set()
    while ev.calls<BUDGET:
        codes=rng.integers(N,size=(128,N-2)) if source is None else policy.sample(128,rng)
        for code in codes:
            if ev.calls==BUDGET:break
            c=transform(code,kind,trng)
            erng=np.random.default_rng(np.random.SeedSequence([seed,episodes,391]))
            out=optimize(c,ev,erng,max_swaps=10,strategy='single',budget=min(500,BUDGET-ev.calls))
            a,b=out['initial'],out['record']; episodes+=1; initial+=a[1];ends+=b[1]
            alphas.append(a[4]);init_scores.append(float(a[0])); final_ids.add(b[2])
            if b[1]:success_ids.add(b[2])
    return dict(key=key,source=source,target=target,score=score,seed=seed,kind=kind,source_sha256=digest,
                calls=ev.calls,episodes=episodes,initial_hits=initial,endpoint_hits=ends,candidate_hits=ev.successes,
                unique_hits=len(ev.hit_ids),unique_endpoint_hits=len(success_ids),first_hit=ev.first_hit,
                initial_alpha_mean=float(np.mean(alphas)),initial_score_median=float(np.median(init_scores)),
                best=ev.best,witnesses=ev.witnesses,elapsed=time.monotonic()-started)
if __name__=='__main__':
    test_transform()
    p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=84);a=p.parse_args()
    root=pathlib.Path('outputs');root.mkdir(exist_ok=False)
    specs=list(specifications());assert len(specs)==84
    (root/'registered.json').write_text(json.dumps(specs))
    results=[]
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for f in as_completed([ex.submit(run,s) for s in specs]):
            r=f.result();results.append(r)
            (root/(r['key']+'.json')).write_text(json.dumps(r))
            print(r['key'],r['endpoint_hits'],r['candidate_hits'],flush=True)
    (root/'summary.json').write_text(json.dumps(results,indent=2))
