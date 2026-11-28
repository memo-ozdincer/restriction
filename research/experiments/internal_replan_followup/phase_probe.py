#!/usr/bin/env python3
"""Frozen diagnostic of deliberation phases in the selected seed-45 policy.

No optimizer, training, or external actions. Each case's true goal and board
stay identical; only the internal pre-thought goal and duration vary.
"""
from __future__ import annotations
import argparse, hashlib, json, platform
from pathlib import Path
import numpy as np
import base, train


def probe(P, boards):
    nb,mask,obs=base.pack(boards)
    B=len(boards); rows=np.arange(B); pos=np.array([b.root for b in boards])
    candidates=np.array([[p[0] for p in b.options[b.root]] for b in boards])
    correct=np.array([base.true_next(b,b.root) for b in boards])
    alt=obs.copy();rng=np.random.default_rng(723)
    for i,b in enumerate(boards):
        other=[leaf for leaf in b.leaves if base.true_next(
            base.Board(b.adj,b.root,leaf,b.options,b.leaves,b.depth),b.root)!=correct[i]]
        target=int(rng.choice(other))
        alt[i,b.target,1]=0;alt[i,target,1]=1
    def init(observation,ticks):
        _,h,*_=base.forward(P,nb,mask,observation,pos,candidates,np.full(B,ticks),ticks,rng,cache=False)
        return h
    states={'fresh':None,'same6':init(obs,6),'changed6':init(alt,6),
            'same12':init(obs,12),'changed12':init(alt,12)}
    results={}
    for ticks in range(3,43,3):
        values={}
        for name,h in states.items():
            pr,*_=base.forward(P,nb,mask,obs,pos,candidates,np.full(B,ticks),ticks,rng,cache=False,h0=h)
            values[name]=float(pr[rows,correct].mean())
        results[str(ticks)]=values
    # Exact same-goal carryover is continuous full deliberation.
    for ticks in range(3,31,3):
        assert abs(results[str(ticks)]['same6']-results[str(ticks+6)]['fresh'])<1e-7
        assert abs(results[str(ticks)]['same12']-results[str(ticks+12)]['fresh'])<1e-7
    # On the long split, goal invisible to both first-neighbor readouts at 6.
    assert abs(results['6']['fresh']-.5)<.05
    return results


def main():
    here=Path(__file__).resolve().parent
    p=argparse.ArgumentParser()
    p.add_argument('--checkpoint',type=Path,default=here.parent/'internal_computation_followup/results/internal_replan_followup/results/replan_interrupt-45.json')
    p.add_argument('--out',type=Path,default=here/'phase_probe.json')
    a=p.parse_args();raw=a.checkpoint.read_bytes();source=json.loads(raw)
    assert source['seed']==45 and source['config']['mode']=='replan_interrupt'
    P={k:np.array(v,'f') for k,v in source['weights'].items()}
    result={'checkpoint':a.checkpoint.name,'checkpoint_sha256':hashlib.sha256(raw).hexdigest(),
            'policy_seed':45,'mode':'replan_interrupt','boards_per_bank':256,
            'metric':'mean exact probability of selecting the correct first branch; not full episode success',
            'old_goal_draw_seed':723,'ticks_after_prethought':list(range(3,43,3)),
            'bank_seeds':{'main':90003,'stress':190003},'numpy':np.__version__,'platform':platform.platform(),
            'main':probe(P,train.banks(256)['long']),'stress':probe(P,train.banks(256,True)['long'])}
    a.out.write_text(json.dumps(result,indent=2)+'\n')
    print('Frozen diagnostic verified and saved:',a.out)
if __name__=='__main__':main()
