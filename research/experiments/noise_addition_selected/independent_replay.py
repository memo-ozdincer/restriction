"""Read-only independent exact whole-word replay and compact descriptive results."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import base, run

PAIRS=((5,6),(8,12),(16,32),(32,64))
KINDS=('random','balanced','propagate')

def integer_label(x):
    width=x.shape[1]-1
    # Direct Python integer arithmetic, independent of training's ripple verifier.
    sums=[sum(int(z[i+1,0])<<i for i in range(width))+
          sum(int(z[i+1,1])<<i for i in range(width))+int(z[0,3]) for z in x]
    bits=np.array([[(s>>i)&1 for i in range(width+1)] for s in sums],dtype=np.int64)
    return sums,bits

def check_policy(w,r):
    n=r['config']['eval_n'];worst=0.;panels=0
    for width,t in PAIRS:
        for i,kind in enumerate(KINDS):
            seed=97000+width+1000*i
            x,expected=base.tasks(np.random.default_rng(seed),n,width,kind)
            sums,y=integer_label(x)
            assert np.array_equal(expected,y)
            p,_,_=base.forward(w,x,t)
            q=np.where(y,p,1-p).astype(np.float64)
            sampled=(np.random.default_rng(seed+45678).random(y.shape)<p)
            got=[sum(int(b)<<i for i,b in enumerate(row)) for row in sampled]
            greedy=[sum(int(b)<<i for i,b in enumerate(row)) for row in (p>.5)]
            old=r['eval'][f'{width}-{kind}'][str(t)]
            assert sum(a==b for a,b in zip(got,sums))==old['sampled']
            assert sum(a==b for a,b in zip(greedy,sums))==old['greedy']
            diff=max(abs(np.prod(q,1).mean()-old['exact']),abs(q.mean()-old['mean_bit_accuracy']),
                     float(np.max(abs(q.mean(0)-old['per_bit_exact']))))
            assert diff<1e-6
            worst=max(worst,diff);panels+=1
    return worst,panels

def summarize(directory):
    directory=Path(directory)
    files=[p for p in directory.glob('*.json') if p.name!='summary.json']
    data={}
    for f in files:
        r=json.loads(f.read_text());key=(r['config']['mode'],r['config']['stream']);assert key not in data
        data[key]=r
    assert set(data)=={(m,j) for m in run.MODES for j in run.STREAMS}
    _,_,_,info=run.load(run.ROOT/'checkpoint.npz',run.ROOT/'checkpoint.json')
    worst=0.;panels=0
    for j in run.STREAMS:
        group=[data[m,j] for m in run.MODES]
        for k in ('initial_hash','initial_rng_hash','final_rng_hash','task_stream_hash','source_checkpoint_sha256'):
            assert len({r[k] for r in group})==1,(j,k)
        for r in group:
            assert r['initial_hash']==info['source_fork_hash']
            for k in ('attempts','forward_ticks','backward_ticks','forward_node_ticks','backward_node_ticks'):
                assert r['counts'][k]==group[0]['counts'][k]
            assert r['widths']==group[0]['widths']
            w={k:np.array(z,'f') for k,z in r['weights'].items()}
            diff,nn=check_policy(w,r);worst=max(worst,diff);panels+=nn
    before=data['fixed',0]['before'];assert all(r['before']==before for r in data.values())
    out={'checked_policies':len(data),'checked_panels':panels,'max_discrepancy':worst,
         'base_seed':43,'continuation_streams':list(run.STREAMS),'before':{},'after':{}}
    for width,t in PAIRS:
        for kind in KINDS:
            split=f'{width}-{kind}';name=f'{split}/{t}'
            keys=('exact','mean_bit_accuracy','carry_exact','greedy','sampled','n')
            out['before'][name]={k:before[split][str(t)][k] for k in keys}
            out['after'][name]={m:{k:[data[m,j]['eval'][split][str(t)][k] for j in run.STREAMS]
                                  for k in keys} for m in run.MODES}
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--out',required=True);a=p.parse_args()
    r=summarize(a.directory);Path(a.out).write_text(json.dumps(r,indent=2)+'\n')
    print(r['checked_policies'],r['checked_panels'],r['max_discrepancy'])
