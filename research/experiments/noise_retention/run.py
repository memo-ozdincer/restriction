import argparse,copy,hashlib,json,time
from pathlib import Path
import numpy as np
import corridor as c

MODES=('noise-retain','fixed-retain','noise-reset','fixed-reset')
def digest(P,m,v,rngs):
    return hashlib.sha256(b''.join(a.tobytes() for z in (P,m,v) for a in z.values())+json.dumps([r.bit_generator.state for r in rngs],sort_keys=True).encode()).hexdigest()
def clone(x): return copy.deepcopy(x)
def evaluate(P,n):
    banks={'same':c.bank(90001,n,2,1,2),'longer':c.bank(90002,n,2,2,3),'long':c.bank(90003,n,2,4,6),
           'fresh_long':c.bank(93001,n,2,4,6),'fresh_deeper':c.bank(93002,n,3,3,4)}
    return {k:{str(t):c.evaluate(P,b,t) for t in (6,18,32)} for k,b in banks.items()}
def main(a):
    start=time.monotonic()
    P=c.init_params(np.random.default_rng(a.seed),12);m={k:np.zeros_like(z) for k,z in P.items()};v=clone(m)
    rngs=[np.random.default_rng(a.seed+i) for i in (1000,2000,3000)]
    prefix=0
    for i in range(1,a.prefix+1):
        boards=[c.make_board(rngs[0]) for _ in range(24)]
        g,r=c.weighted_training_batch(P,boards,4,rngs[1],rngs[2],'fixed' if i<=100 else 'hidden_noise')
        c.update(P,m,v,g,i,.003);prefix+=r['wins']
    fh=digest(P,m,v,rngs);initial=clone((P,m,v,rngs));base=evaluate(P,a.eval_n)
    prefix_ref=Path(a.reference)/f'hidden_noise-{a.seed}.json' if a.reference else None
    ref_diff=None;ref_checks=None
    if prefix_ref:
        old=json.loads(prefix_ref.read_text())
        assert old['config']['seed']==a.seed and old['config']['updates']==a.prefix and old['config']['prefix']==100 and old['config']['mode']=='hidden_noise' and old['config']['switch_back'] is None
        ref_checks={'historical_wins':old['training_counts']['wins'],'replayed_wins':prefix,'historical_long18':old['eval']['long']['18']['exact_mean_success'],'replayed_long18':base['long']['18']['exact_mean_success']}
        ref_diff=max(float(np.max(np.abs(P[k]-np.array(old['weights'][k],'f')))) for k in P)
        # Historical Mac/AMD trajectories may diverge due to stochastic
        # threshold effects; report rather than claim exact historical replay.
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    (out/f'checkpoint-{a.seed}.json').write_text(json.dumps({'seed':a.seed,'step':a.prefix,'fork_hash':fh,'weights':{k:x.tolist() for k,x in P.items()},'m':{k:x.tolist() for k,x in m.items()},'v':{k:x.tolist() for k,x in v.items()},'rng':[r.bit_generator.state for r in rngs]},indent=2))
    for mode in MODES:
        P,m,v,rngs=clone(initial)
        assert digest(P,m,v,rngs)==fh
        if mode.endswith('reset'):
            m={k:np.zeros_like(z) for k,z in P.items()};v=clone(m)
        records=[{'step':0,'eval':base,'parameter_drift':0.,'nonzero':0,'zero_moved':0,'wins':0}]
        counts={'nonzero':0,'zero_moved':0,'wins':0,'active_ticks':0,'padded_ticks':0,'attempts':0,'primitive_moves':0}
        for i in range(1,a.updates+1):
            boards=[c.make_board(rngs[0]) for _ in range(24)]
            g,r=c.weighted_training_batch(P,boards,4,rngs[1],rngs[2],'hidden_noise' if mode.startswith('noise') else 'fixed')
            before=clone(P);nz=any(np.any(x) for x in g.values())
            c.update(P,m,v,g,i if mode.endswith('reset') else a.prefix+i,.003)
            counts['nonzero']+=int(nz);counts['zero_moved']+=int(not nz and any(not np.array_equal(P[k],before[k]) for k in P))
            for k in ('wins','active_ticks','padded_ticks','attempts','primitive_moves'):counts[k]+=r[k]
            if i in set([1,5,20,50,100,a.updates]):
                records.append({'step':i,'eval':evaluate(P,a.eval_n),'parameter_drift':float(np.sqrt(sum(np.sum((P[k]-initial[0][k])**2) for k in P))),**counts})
        assert counts['active_ticks']==a.updates*24*4*2*6
        assert counts['padded_ticks']==a.updates*24*4*2*10 and counts['attempts']==a.updates*24*4
        result={'seed':a.seed,'mode':mode,'config':vars(a),'fork_hash':fh,'reference_max_weight_diff':ref_diff,'reference_checks':ref_checks,'prefix_wins':prefix,'records':records,'weights':{k:x.tolist() for k,x in P.items()},'elapsed_s':time.monotonic()-start}
        (out/f'{mode}-{a.seed}.json').write_text(json.dumps(result,indent=2))
        print(mode,a.seed,records[-1]['eval']['fresh_long']['18']['exact_mean_success'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--prefix',type=int,default=600);p.add_argument('--updates',type=int,default=200);p.add_argument('--eval-n',type=int,default=128);p.add_argument('--reference');p.add_argument('--out',required=True);main(p.parse_args())
