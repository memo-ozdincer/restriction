"""Long paired evolution. Save the champion at each predeclared evaluation."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import json
import numpy as np
from pseudo_hill.pinball_start_distribution import Course, POP, PARAMS, HOLD, ROLLOUTS, free_starts, stream, rollout

OUT=Path(__file__).resolve().parent
SEEDS=list(range(617001,617009))
METHODS=('adaptive','fixed60')
STAGES=[0,5,10,20,40,60,80,100,150,200,250,300,400,500,600,700,800,900,1000]

def run(pair):
    seed,method=pair
    course=Course()
    pop=stream(seed,1).normal(0,.7,(POP,PARAMS))
    champion=pop[0].copy()
    starts=np.tile(course.start,(ROLLOUTS,1))
    test_starts=np.tile(course.start,(128,1))
    blocks=course.c.horizon//HOLD
    probes=stream(seed,102).normal(0,.45,(blocks,128,2))
    history={}
    training_rates=[]
    switch=None
    for g in range(STAGES[-1]+1):
        if g in STAGES:
            hits,_=rollout(course,champion[None],test_starts,probes)
            history[g]=dict(wins=int(hits.sum()),weights=champion.tolist(),switch_after=switch)
            path=OUT/f'{seed}-{method}.json'
            tmp=path.with_suffix('.tmp')
            tmp.write_text(json.dumps(history,separators=(',',':')))
            tmp.replace(path)
        if g==STAGES[-1]:
            break
        if switch is None:
            if method=='fixed60' and g==60:
                switch=g
            if method=='adaptive' and g>=40 and g%20==0:
                gain=np.mean(training_rates[-20:])-np.mean(training_rates[-40:-20])
                if gain<.01:
                    switch=g
        resets=free_starts(course,stream(seed,2,g),ROLLOUTS) if switch is None else starts
        noise=stream(seed,3,g).normal(0,.45,(blocks,ROLLOUTS,2))
        hits,_=rollout(course,pop,resets,noise)
        training_rates.append(float(hits.mean()))
        scores=hits.sum(axis=1)
        rng=stream(seed,4,g)
        order=np.lexsort((rng.random(POP),-scores))
        champion=pop[order[0]].copy()
        parents=pop[rng.choice(order[:4],POP-1)]
        pop=np.vstack([champion,parents+rng.normal(0,.24,parents.shape)])

if __name__=='__main__':
    design=dict(seeds=SEEDS,stages=STAGES,methods=METHODS,primary='First two consecutive evaluation checkpoints with mean entrance hit rate >=25%; report first and confirmation. Finish full 1000 generations regardless.',tests_per_seed=128,switch_rule='Adaptive: first 20-generation boundary at or after 40 where population mean random-start training win rate grows by less than .01 versus previous 20. Fixed: switch after 60. One-way, same population. No evaluation results used for switching.')
    (OUT/'design.json').write_text(json.dumps(design,indent=2))
    with ProcessPoolExecutor(8) as pool:
        list(pool.map(run,[(s,m) for s in SEEDS for m in METHODS]))
