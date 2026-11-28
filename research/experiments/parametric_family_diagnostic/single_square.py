"""Follow-up separating constituent construction from simultaneous pair search."""
import argparse,json,time
from pathlib import Path
import numpy as np
from run import evaluate_expression,square_ok,describe,sample,TRAIN,HOLDOUT,LENGTHS,tests
def bank_scores(x,ns):
    return np.concatenate([np.stack([square_ok(evaluate_expression(x[z:z+128],n),n) for n in ns],axis=1) for z in range(0,len(x),128)])
def scalar_check(seq,n):
    def scalar(i,j):
        r=[i,j,n,*range(6)]
        for k in range(3):
            op,a,b=seq[3*k:3*k+3];x,y=r[a],r[b]
            vals=(x+y,x-y,x*y,x//(y or 1),x%(abs(y) or 1),min(x,y),max(x,y),abs(x-y))
            r.append(min(1_000_000,max(-1_000_000,vals[op])))
        return r[-1]%n
    g=[[scalar(i,j) for j in range(n)]for i in range(n)]
    target=set(range(n))
    return (all(set(row)==target for row in g) and all(set(col)==target for col in zip(*g))
        and {g[i][i] for i in range(n)}==target and {g[i][n-1-i] for i in range(n)}==target)
def run(mode,seed):
    start=time.monotonic();rng=np.random.default_rng(seed);ns=(5,) if mode=='single' else TRAIN
    b=192 if mode=='single' else 64
    probs=[np.ones(k)/k for k in LENGTHS[:9]]
    best=None;bestscore=-1;first=None;calls=0;hist=[];allhits=0
    for g in range(128):
        x=sample(probs,b,rng);m=bank_scores(x,ns);score=m.sum(axis=1);calls+=b*len(ns)
        order=rng.permutation(b);order=order[np.argsort(-score[order],kind='stable')]
        if score[order[0]]>bestscore:bestscore=int(score[order[0]]);best=x[order[0]].tolist()
        hits=int((score==len(ns)).sum());allhits+=hits
        if hits and first is None:first=calls-b*len(ns)
        if mode!='random' and score.max()>0:
            elite=x[order[:max(1,b//10)]]
            for j,k in enumerate(LENGTHS[:9]):
                counts=np.bincount(elite[:,j],minlength=k)+0.3
                probs[j]=.8*probs[j]+.2*counts/counts.sum()
        hist.append({"generation":g,"calls":calls,"hit_programs":hits,"best":bestscore})
    assert calls==24576
    best_eval={str(n):scalar_check(best,n) for n in TRAIN+HOLDOUT}
    erng=np.random.default_rng(seed+58385);frozen=sample(probs,5000,erng);scores=bank_scores(frozen,TRAIN+HOLDOUT)
    # Recheck distinct full-bank successful executable programs; repeated programs share deterministic semantics.
    full={tuple(frozen[z]) for z in np.flatnonzero(scores.all(axis=1))}
    for program in full:assert all(scalar_check(program,n) for n in TRAIN+HOLDOUT)
    return dict(mode=mode,seed=seed,calls=calls,all_training_hits=allhits,first_hit_batch_start=first,
        best_train_score=bestscore,best=best,best_program=describe(best+best)[0],best_eval=best_eval,
        evaluation_calls=5000*len(TRAIN+HOLDOUT),frozen_per_task_hits=scores.sum(axis=0).tolist(),
        frozen_train_all=int(scores[:,:len(TRAIN)].all(axis=1).sum()),frozen_heldout_all=int(scores[:,len(TRAIN):].all(axis=1).sum()),
        frozen_all=int(scores.all(axis=1).sum()),distinct_full_bank_programs_verified=len(full),history=hist,
        probabilities=[p.tolist() for p in probs],elapsed=time.monotonic()-start)
if __name__=='__main__':
    tests();p=argparse.ArgumentParser();p.add_argument('--mode',choices=('random','single','family'),required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--output',required=True);a=p.parse_args()
    r=run(a.mode,a.seed);Path(a.output).write_text(json.dumps(r,indent=2))
    print({k:v for k,v in r.items() if k not in ['history','probabilities']},flush=True)
