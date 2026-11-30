"""Independent dense-value recurrence for all new terminal policies."""
import train_loop as L
import numpy as np, json, hashlib
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp

def worker(seed):
    e=L.e;r=e.r;out=e.HERE/'results';d=json.loads((out/f'loop{seed}.json').read_text())
    a,b=d['phases']['ordinary'][0],d['phases']['periodic'][0]
    assert a['counts']==b['counts'] and a['before_blend']==b['before_blend'] and a['moment_hash']==b['moment_hash']
    rows=[]
    ids=np.arange(len(r.ST))
    masked=r.T.copy();masked[masked<0]=len(ids)
    goal=r.L==2
    low=r.LOW>=0
    for mode,filename in [('loop_ordinary','ordinary'),('loop_periodic','periodic'),('final_last','final_last'),('final_common','final_common')]:
        file=out/f'loop-{seed}-{filename}.npz'
        with np.load(file) as z:p=e.policy([z[f'w{i}'] for i in range(4)])
        pr=np.concatenate([p.probs(ids[i:i+8192]) for i in range(0,len(ids),8192)]).astype('f8')
        pr/=pr.sum(1,keepdims=True); v=np.r_[goal.astype('f8'),0.];en=np.r_[low.astype('f8'),0.]
        for _ in range(64):
            v[:-1]=(pr*v[masked]).sum(1);v[np.flatnonzero(goal)]=1
            en[:-1]=(pr*en[masked]).sum(1);en[np.flatnonzero(low)]=1
        expect=next(x['rows'] for x in d['modes'] if x['mode']==mode)
        dv=max(abs(q['success']-v[q['root']]) for q in expect)
        de=max(abs(q['entry']-en[q['root']]) for q in expect)
        assert dv<1e-9 and de<1e-9
        # Fresh native replay as independent verifier path check; not used as evidence/selection.
        sample=r.evaluate([p],L.BASE,16,64,777000+seed)
        rows.append(dict(mode=mode,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),max_abs_success_dp=dv,max_abs_entry_dp=de,independent_success_samples=sum(q['won'] for q in sample),sampled_calls=sum(q['calls'] for q in sample),independent_replayed_moves=sum(q['replay_moves'] for q in sample)))
    return dict(seed=seed,first_phase_identical=True,rows=rows)

if __name__=='__main__':
    L.setup()
    with ProcessPoolExecutor(max_workers=4,mp_context=mp.get_context('fork')) as p: res=list(p.map(worker,[42,43,44,45]))
    (L.e.HERE/'results'/'verification.json').write_text(json.dumps(res,indent=2))
    print('verified',len(res),'seeds × 4 saved final policies')
