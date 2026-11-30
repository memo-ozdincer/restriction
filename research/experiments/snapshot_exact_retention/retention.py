import argparse,copy,hashlib,json,time
from pathlib import Path
import numpy as np
import corridor as c
import run as a
MODES=('same-retain','fixed-retain','same-reset','fixed-reset','fixed-skipzero','fixed-momentum-only')
def clone(x):return copy.deepcopy(x)
def norm(d):return float(np.sqrt(sum(float(np.sum(z*z)) for z in d.values())))
def digest(P,m,v,rngs):return a.hash_state(P,m,v,rngs)
def evaluate(P,n):
    banks={'same':c.bank(90001,n,2,1,2),'longer':c.bank(90002,n,2,2,3),'long':c.bank(90003,n,2,4,6),'fresh_long':c.bank(99101,n,2,4,6),'fresh_deeper':c.bank(99102,n,3,3,4),'fresh_verylong':c.bank(99103,n,2,7,9)}
    return {k:{str(t):c.evaluate(P,b,t) for t in (6,18,32)} for k,b in banks.items()}
def reconstruct(seed,prefix):
    P=c.init_params(np.random.default_rng(seed),12);m={k:np.zeros_like(z) for k,z in P.items()};v=clone(m)
    rngs=[np.random.default_rng(seed+i) for i in (1000,2000,3000,4000,5000)];wins=0;board_digest=hashlib.sha256()
    for i in range(1,prefix+1):
        boards=[c.make_board(rngs[0]) for _ in range(24)];board_digest.update(repr(boards).encode())
        if i<=100:g,r=c.weighted_training_batch(P,boards,4,rngs[1],rngs[2],'fixed')
        else:g,r=a.archive_batch(P,boards,4,*rngs[1:],'same',.1)
        c.update(P,m,v,g,i,.003);wins+=r['wins']
    return (P,m,v,rngs),wins,board_digest.hexdigest()
def step(P,m,v,g,mode,clock):
    nz=any(np.any(x) for x in g.values());before=clone(P)
    if mode=='fixed-skipzero' and not nz:return clock,0.,False
    clock+=1
    apply={k:np.zeros_like(z) for k,z in g.items()} if mode=='fixed-momentum-only' else g
    c.update(P,m,v,apply,clock,.003)
    drift=norm({k:P[k]-z for k,z in before.items()})
    return clock,drift,nz
def main(args):
    start=time.monotonic();initial,wins,board_hash=reconstruct(args.seed,args.prefix)
    P,m,v,rngs=initial;fh=digest(*initial);ev=evaluate(P,args.eval_n)
    ref=json.loads((Path(args.reference)/f'same-{args.seed}.json').read_text())
    assert ref['config']['seed']==args.seed and ref['config']['mode']=='same'
    old={k:np.asarray(v,'f') for k,v in ref['weights'].items()}
    refinfo={'max_weight_diff':max(float(np.max(np.abs(P[k]-old[k]))) for k in P),'wins':wins,'historical_wins':ref['training_counts']['wins'],'train_board_hash_match':board_hash==ref['train_board_sha256'],'historical_long18':ref['eval']['long']['18']['exact_mean_success'],'reconstruction_long18_256':c.evaluate(P,c.bank(90003,256,2,4,6),18)['exact_mean_success']}
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    (out/f'fork-{args.seed}.json').write_text(json.dumps({'seed':args.seed,'hash':fh,'reference':refinfo,'weights':{k:z.tolist() for k,z in P.items()},'m':{k:z.tolist() for k,z in m.items()},'v':{k:z.tolist() for k,z in v.items()},'rng':[r.bit_generator.state for r in rngs]},indent=2))
    for mode in MODES:
        P,m,v,rngs=clone(initial);assert digest(P,m,v,rngs)==fh
        clock=args.prefix
        if mode.endswith('reset'):m={k:np.zeros_like(z) for k,z in P.items()};v=clone(m);clock=0
        counts={'wins':0,'attempts':0,'active_ticks':0,'padded_ticks':0,'nonzero':0,'zero_moved':0,'actual_moved':0}
        records=[{'step':0,'evaluation':ev,'counts':clone(counts),'drift':0.}];steps=[]
        for i in range(1,args.updates+1):
            boards=[c.make_board(rngs[0]) for _ in range(24)]
            g,r=a.archive_batch(P,boards,4,*rngs[1:],'same' if mode.startswith('same') else 'fixed',.1)
            gn=norm(g);clock,delta,nz=step(P,m,v,g,mode,clock)
            for k in ('wins','attempts','active_ticks','padded_ticks'):counts[k]+=r[k]
            counts['nonzero']+=int(nz);counts['zero_moved']+=int(not nz and delta>0);counts['actual_moved']+=int(delta>0)
            steps.append({'step':i,'gradient_norm':gn,'step_norm':delta,'optimizer_clock':clock,'wins':r['wins']})
            if i in {1,5,10,20,50,100,args.updates}:
                records.append({'step':i,'evaluation':evaluate(P,args.eval_n),'counts':clone(counts),'drift':norm({k:P[k]-initial[0][k] for k in P})})
        assert counts['attempts']==args.updates*96 and counts['active_ticks']==counts['padded_ticks']==args.updates*1440
        res={'config':vars(args),'mode':mode,'seed':args.seed,'fork_hash':fh,'reference':refinfo,'records':records,'steps':steps,'weights':{k:z.tolist() for k,z in P.items()},'elapsed':time.monotonic()-start}
        (out/f'{mode}-{args.seed}.json').write_text(json.dumps(res,indent=2))
        print(mode,args.seed,refinfo['reconstruction_long18_256'],records[-1]['evaluation']['fresh_long']['18']['exact_mean_success'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--prefix',type=int,default=600);p.add_argument('--updates',type=int,default=200);p.add_argument('--eval-n',type=int,default=128);p.add_argument('--reference',default='reference');p.add_argument('--out',required=True);main(p.parse_args())
