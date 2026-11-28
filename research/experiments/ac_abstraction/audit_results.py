"""Offline final checkpoint re-evaluation and program-effect diagnostic."""
import argparse,json
from pathlib import Path
from collections import Counter
import numpy as np
import train
from environment import A,GOALS,independent_step

def audit_programs(p,env,mode,lib,seed):
    states,tr,dist,f,_,pools=env
    rng=np.random.default_rng(seed)
    roots=train.choose_start(pools[2:],rng,2048)
    n=len(roots); x=f[roots]; h=np.tanh(x@p['W']+p['b']); lo=h@p['V']+p['c']
    # Hypothesis diagnostic, not a behavioral claim: conditional on a chunk
    # decision, compare this macro policy to equal-length random primitives
    # and the same trained primitive head with state feedback each move.
    opt=train.sample(train.softmax(lo[:,A:]),rng)
    ll=train.LENS[opt]; chosen=np.full((n,4),-1,np.int16)
    if mode=='endogenous':
        prev=np.zeros(n,np.int32)
        for j in range(4):
            z=lo[:,:A]+p['O'][opt,j]
            if j:z+=p['P'][prev]
            aa=train.sample(train.softmax(z),rng); chosen[:,j]=np.where(ll>j,aa,-1);prev=aa
    else:chosen=lib[opt]
    c=roots.copy();r=roots.copy();q=roots.copy();rows=np.arange(n)
    profiles=Counter()
    for j in range(4):
        ca=np.maximum(chosen[:,j],0)
        ra=rng.integers(A,size=n)
        pp=train.softmax(np.tanh(f[q]@p['W']+p['b'])@p['V'][:,:A]+p['c'][:A])
        qa=train.sample(pp,rng)
        use=ll>j
        c=np.where(use&(c>=len(GOALS)),tr[c,ca],c)
        r=np.where(use&(r>=len(GOALS)),tr[r,ra],r)
        q=np.where(use&(q>=len(GOALS)),tr[q,qa],q)
    for i in range(n):
        s=states[roots[i]]
        for a in chosen[i,:ll[i]]:
            t=independent_step(s,int(a))
            if sum(map(len,t))<=train.CAP:s=t
            if s in GOALS:break
        assert s==states[c[i]]
        profiles[(int(opt[i]),tuple(chosen[i,:ll[i]]))]+=1
    return dict(n=n,lengths=np.bincount(ll).tolist(),distinct_generated_programs=len(profiles),
                top_programs=[[int(i),list(map(int,a)),n] for (i,a),n in profiles.most_common(16)],
                selected_macro_probability=float(np.mean(train.softmax(lo)[:,A:].sum(1))),
                comparisons={k:dict(mean_distance_drop=float((dist[roots]-dist[t]).mean()),
                                    improvements=int((dist[t]<dist[roots]).sum()),
                                    regressions=int((dist[t]>dist[roots]).sum()),
                                    noop=int((t==roots).sum()),
                                    terminal=int((t<len(GOALS)).sum())) 
                             for k,t in [('program',c),('random',r),('feedback_primitives',q)]})

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('results',type=Path);a.add_argument('--out',type=Path,required=True);a.add_argument('--balanced',action='store_true');args=a.parse_args()
    if args.balanced:
        import train_balanced as train
    env=train.build_env();records=[]
    for path in sorted(args.results.glob('*-*.json')):
        x=json.loads(path.read_text());p={k:np.array(v,dtype='f') for k,v in x['weights'].items()};lib=np.array(x['library'])
        assert x['final']['hits']==x['final']['verified']
        # Fresh roots and randomness, exact replay of all accepted paths.
        ev=train.evaluate(p,env,x['seed']+75201,x['mode'],lib,np.zeros(len(env[0]),bool))
        for item in ev:
            for k in ('never_visited','off_never_hits','on_never_hits'):item.pop(k,None)
        audit=dict(mode=x['mode'],seed=x['seed'],fresh_eval=ev)
        if x['mode']!='primitive':
            audit['program_effect']=audit_programs(p,env,x['mode'],lib,x['seed']+87601)
        records.append(audit)
    args.out.write_text(json.dumps(records,indent=2));print('audited',len(records),'checkpoints')
