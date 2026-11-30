import argparse,json,hashlib
from pathlib import Path
import numpy as np
import run,base
def audit(path):
    p=Path(path);rows=[json.loads(f.read_text()) for f in p.glob('*.json') if f.name!='summary.json'];assert len(rows)==24
    d={(r['config']['mode'],r['config']['optimizer'],r['config']['seed']):r for r in rows};assert len(d)==24
    summary=[]
    for seed in range(42,46):
        group=[d[m,o,seed] for m in run.MODES for o in run.OPTIMIZERS]
        for key in ('fork_hash','task_hash'):
            assert len({r[key] for r in group})==1,key
        for key in ('attempts','active_forward','padded_forward','active_backward','padded_backward'):
            assert len({r['counts'][key] for r in group})==1,key
        for r in group:
            cfg=r['config'];mode=cfg['mode'];o=cfg['optimizer']
            f=p/f'{mode}-{o}-{seed}.npz';assert hashlib.sha256(f.read_bytes()).hexdigest()==r['trajectory_sha256']
            with np.load(f) as z:
                assert len(z['weights'])==len(z['m'])==len(z['v'])==len(z['clock'])==len(r['dense'])==len(r['rng_trajectory'])==cfg['updates']-99
                P,m,v=(run.unflat(z[k][-1],r['tensor_shapes']) for k in ('weights','m','v'))
                assert run.digest_arrays(P,m,v)==r['final_hash']
                assert int(z['clock'][-1])==100+r['counts']['optimizer_calls']
                if o=='skipzero':assert r['counts']['zero_gradient_motion']==0 and r['counts']['optimizer_calls']==r['counts']['nonzero_gradient']
                elif o=='current':assert r['counts']['zero_gradient_motion']==0 and r['counts']['optimizer_calls']==cfg['updates']-100
                else:assert r['counts']['optimizer_calls']==cfg['updates']-100
                bank=base.bank(98777,cfg['dense_n'],2,4,6)
                for s in sorted({100,cfg['updates']}|set(r['episodes']['entries'][:1])|set(r['episodes']['losses'][:1])):
                    P=run.unflat(z['weights'][s-100],r['tensor_shapes']);v0=base.evaluate(P,bank,32)['exact_mean_success']
                    assert abs(v0-r['dense'][s-100][1])<1e-6
            assert run.episodes(r['dense'])==r['episodes']
            summary.append(dict(mode=mode,optimizer=o,seed=seed,entries=r['episodes']['entries'],losses=r['episodes']['losses'],excursions=r['episodes']['excursions'],
                                peak=max(x[1] for x in r['dense']),final=r['dense'][-1][1],fresh=r['fresh'],counts=r['counts'],historical_max_weight_diff=r['historical_max_weight_diff']))
            print(mode,o,seed,'entries',r['episodes']['entries'],'loss',r['episodes']['losses'],'final',round(r['dense'][-1][1],4),flush=True)
    (p/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path');audit(p.parse_args().path)
