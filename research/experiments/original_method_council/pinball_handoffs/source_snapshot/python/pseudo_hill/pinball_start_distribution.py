"""Paired binary-fitness evolution from uniform free-space or entrance resets."""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from .pinball import Course, ROOT

POP, GENERATIONS, ROLLOUTS, HOLD, HIDDEN = 16, 20, 4, 8, 8
SEEDS = list(range(612001,612017))
METHODS = ['entrance','varied']
PARAMS = 6*HIDDEN+(HIDDEN+1)*2


def free_starts(course,rng,n):
    points=[]
    while len(points)<n:
        p=rng.uniform(0,1,(2*n,2))
        valid=course.valid(p)&(np.linalg.norm(p-course.goal,axis=1)>=course.goal_radius)
        points.extend(p[valid])
    return np.asarray(points[:n])


def rollout(course,weights,starts,noise,record=False):
    pop,n=len(weights),len(starts)
    states=course.initial(pop*n)
    states[:,:2]=np.tile(starts,(pop,1))
    hit=np.zeros((pop,n),bool)
    a=np.zeros((pop*n,6))
    w1=weights[:,:6*HIDDEN].reshape(pop,6,HIDDEN)
    w2=weights[:,6*HIDDEN:].reshape(pop,HIDDEN+1,2)
    commands=[]
    for frame in range(course.c.horizon):
        if frame%HOLD==0:
            obs=course.observation(states)[:,:5].reshape(pop,n,5)
            hidden=np.tanh(obs@w1[:,:5]+w1[:,None,5])
            out=np.tanh(hidden@w2[:,:HIDDEN]+w2[:,None,HIDDEN]+noise[frame//HOLD])
            a[:,:2]=out.reshape(-1,2)
            if record: commands.append(out.copy())
        states,_,_=course.advance(states,a)
        hit|=course.success(states).reshape(pop,n)
    return hit,commands


def stream(seed,key,g=0):
    return np.random.default_rng([seed,key,g])


def train(args):
    seed,method,folder=args
    c=Course()
    blocks=(c.c.horizon+HOLD-1)//HOLD
    pop=stream(seed,1).normal(0,.7,(POP,PARAMS))
    initial=pop[0].copy()
    generations=[]
    for g in range(GENERATIONS):
        varied=free_starts(c,stream(seed,2,g),ROLLOUTS)
        use_varied = method == 'varied' or (method == 'alternating' and g % 2 == 0)
        starts = varied if use_varied else np.tile(c.start,(ROLLOUTS,1))
        noise=stream(seed,3,g).normal(0,.45,(blocks,ROLLOUTS,2))
        hits,_=rollout(c,pop,starts,noise)
        scores=hits.sum(axis=1)
        rng=stream(seed,4,g)
        order=np.lexsort((rng.random(POP),-scores))
        generations.append(dict(hits=int(hits.sum()),best=int(scores.max()),different=bool(scores.min()!=scores.max())))
        champion=pop[order[0]].copy()
        if g+1<GENERATIONS:
            parents=pop[rng.choice(order[:4],POP-1)]
            pop=np.vstack([champion,parents+rng.normal(0,.24,parents.shape)])
    policies=np.stack([initial,champion])
    test={}
    example=None
    for condition in ('entrance','varied'):
        starts=(np.tile(c.start,(32,1)) if condition=='entrance' else free_starts(c,stream(seed,101),32))
        noise=stream(seed,102).normal(0,.45,(blocks,32,2))
        hits,commands=rollout(c,policies,starts,noise,record=condition=='entrance')
        test[condition]=hits.astype(int).tolist()
        if condition=='entrance' and hits[1].any():
            j=int(np.flatnonzero(hits[1])[0])
            controls=[chunk[1,j].tolist()+[0]*4 for chunk in commands]
            replay=c.replay(np.repeat(controls,HOLD,axis=0))
            assert replay['won'] and not np.any(replay['residuals'])
            example=dict(controls=controls,frames=len(replay['actions']),test_index=j)
    result=dict(seed=seed,method=method,generations=generations,test=test,initial=initial.tolist(),
                champion=champion.tolist(),example=example)
    (folder/f'{seed}-{method}.json').write_text(json.dumps(result,separators=(',',':')))


if __name__=='__main__':
    if len(sys.argv)==4:
        first,count=map(int,sys.argv[2:])
        SEEDS=list(range(first,first+count))
    folder=Path(sys.argv[1]).resolve()
    folder.mkdir(exist_ok=False)
    c=Course()
    settings=dict(course=c.dictionary(),seeds=SEEDS,methods=METHODS,population=POP,generations=GENERATIONS,
                  rollouts=ROLLOUTS,horizon=c.c.horizon,action_hold=HOLD,observation='x,y,vx,vy,remaining time',
                  reward='1 if hole reached at any frame, else 0. Every rollout simulated for full horizon.',
                  varied='Uniform by area over collision-free non-goal positions at rest. Fresh starts each generation.',
                  optimizer='One elite; top four parents; Gaussian weight mutations, sd .24. Random tie breaks.',
                  paired='Initialization, mutation and policy-noise streams matched. Test uses fresh noise.',
                  primary='Mean official-start hit rate of final champion, 32 episodes per independent training seed.')
    (folder/'design.json').write_text(json.dumps(settings,indent=2))
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(train,[(s,m,folder) for s in SEEDS for m in METHODS]))
