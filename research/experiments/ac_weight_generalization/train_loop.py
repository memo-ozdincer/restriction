import experiment as e
import followup as f
import numpy as np, json, copy, time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
BASE=None
VARIANTS=None

def setup():
    global BASE,VARIANTS
    e.prep();r=e.r;BASE=e.BANK.copy();r.BANK=BASE
    from graph import canon
    mapping={canon(r.ST[t['root']]):t for t in BASE if t['label']=='barrier'}
    VARIANTS=[]
    for i in np.flatnonzero((r.L==10)&(r.LOW<0)):
        t=mapping[canon(r.ST[int(i)])]
        VARIANTS.append(dict(root=int(i),label='barrier_variant',split=t['split'],pair=t['pair'],representative=int(i)==t['root']))
    assert len(VARIANTS)==400

def eval_model(p):
    old=e.BANK;e.BANK=BASE+VARIANTS
    try:rows=f.exact([p])
    finally:e.BANK=old
    for q,m in zip(rows[len(BASE):],VARIANTS):q.update(m)
    return rows

def save(p,out,seed,label):
    np.savez_compressed(out/f'loop-{seed}-{label}.npz',**{f'w{i}':v for i,v in enumerate(p.w)})
def worker(seed):
    t0=time.monotonic();out=e.HERE/'results';r=e.r
    ordinary=r.Policy(seed);arc=r.Reservoir()
    pre,prelog=r.phase(ordinary,arc,seed,0,600,'ordinary',64)
    fork=ordinary.digest()
    result={'seed':seed,'fork':fork,'historic_common_weight_hash':e.digest(e.load(seed,'common')),'reproduced_common_weight_hash':e.digest(ordinary.w),'common':pre,'common_log':prelog,'phases':{},'modes':[]}
    common=copy.deepcopy(ordinary);arc0=copy.deepcopy(arc)
    result['modes'].append(dict(mode='loop_common',rows=eval_model(common)))
    save(common,out,seed,'common')
    final_anchor=None
    for mode in ['ordinary','periodic']:
        p=copy.deepcopy(common);a=copy.deepcopy(arc0);assert p.digest()==fork
        phases=[]
        for start in [600,900,1200]:
            anchor=[v.copy() for v in p.w]
            stat,log=r.phase(p,a,seed,start,start+300,'ordinary',64)
            pre_hash=e.digest(p.w);moment_hash=e.digest(p.m+p.v)
            if mode=='periodic':
                p.w=[(.75*x+.25*y).astype('f') for x,y in zip(p.w,anchor)]
                assert moment_hash==e.digest(p.m+p.v)
            if mode=='ordinary' and start==1200:
                final_anchor=anchor
                ordinary=copy.deepcopy(p)
            phases.append(dict(start=start,counts=stat,log=log,before_blend=pre_hash,after_blend=e.digest(p.w),moment_hash=moment_hash,optimizer_steps=p.n))
        result['phases'][mode]=phases
        save(p,out,seed,mode)
        result['modes'].append(dict(mode='loop_'+mode,rows=eval_model(p)))
    for label,anchor in [('final_last',final_anchor),('final_common',common.w)]:
        p=copy.deepcopy(ordinary)
        p.w=[(.75*x+.25*y).astype('f') for x,y in zip(p.w,anchor)]
        save(p,out,seed,label)
        result['modes'].append(dict(mode=label,rows=eval_model(p)))
    # Historical frozen checkpoint rollback, now evaluated over all certified variants.
    hist=e.load(seed,'ordinary');hc=e.load(seed,'common')
    result['modes'].append(dict(mode='historic_ordinary',rows=eval_model(e.policy(hist))))
    result['modes'].append(dict(mode='historic_rollback',rows=eval_model(e.policy([(.75*x+.25*y).astype('f') for x,y in zip(hist,hc)]))))
    result['seconds']=time.monotonic()-t0
    (out/f'loop{seed}.json').write_text(json.dumps(result,indent=2));print(seed,result['seconds'],flush=True)
if __name__=='__main__':
    setup()
    with ProcessPoolExecutor(max_workers=4,mp_context=mp.get_context('fork')) as p:list(p.map(worker,[42,43,44,45]))
