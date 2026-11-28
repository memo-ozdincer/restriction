"""Reproduce common checkpoints; check directional generalization and reflection."""
import json
from pathlib import Path
import numpy as np
import run as r
HERE=Path(__file__).resolve().parent

def summarize(a):
    result={}
    for gap in sorted(set(a['maps'])):
        inds=np.flatnonzero(np.array(a['maps'])==gap)
        paths=np.array(a['path'])[:,0,inds]
        x=paths//49//15; y=paths//49%15
        crossing=(x>=12).any(0)
        first=np.argmax(x>=12,axis=0)
        ycross=y[first,np.arange(len(inds))]
        result[str(gap+1)]=dict(wins=int((np.array(a['finish_times'])[inds]<=r.T).sum()),
            trials=len(inds),crossing_y=ycross[crossing].tolist(),
            initial_lateral_delta=(y[0]-7).tolist())
    return result

def reflection_check():
    t,c,_=r.ENV
    x,y,vx,vy=r.ST.T
    state_mirror=r.encode(x,14-y,vx,-vy)
    action_mirror=np.array([np.flatnonzero((r.A==[ax,-ay]).all(1))[0] for ax,ay in r.A])
    for g in range(8):
        assert np.array_equal(state_mirror[t[g]],t[7-g][state_mirror][:,action_mirror])
        assert np.array_equal(c[g],c[7-g][state_mirror][:,action_mirror])
    assert state_mirror[r.ROOT]==r.ROOT and np.array_equal(r.GOAL[state_mirror],r.GOAL)
    return dict(exact_transition_automorphism=True,reflected_training_gaps=(9-r.TRAIN).tolist())

def reflected_eval(w,seed):
    maps=np.repeat(r.TEST-1,64)
    noise=r.stream(seed,999).normal(0,.4,(r.T,len(maps),9))
    am=np.array([np.flatnonzero((r.A==[ax,-ay]).all(1))[0] for ax,ay in r.A])
    _,hit,_,_,_,_=r.simulate(np.array(w)[None],7-maps,np.full(len(maps),r.ROOT),
                               np.zeros(len(maps),int),noise[:,:,am])
    return dict(wins=int((hit<=r.T).sum()),trials=len(maps),
                gap8_wins=int((hit[0,maps==7]<=r.T).sum()))

def prefix_coverage():
    t,_,_=r.ENV
    x,y,_,_=r.ST.T
    result={}
    for gap in r.TRAIN:
        d=np.zeros(len(r.ST));d[r.ROOT]=1;acc=np.zeros_like(d)
        for k in range(8):
            d=np.bincount(t[gap-1].ravel(),weights=np.repeat(d/9,9),minlength=len(d))
            acc+=d/8
        result[str(gap)]=dict(below_gap_left=float(acc[(x<12)&(y<gap)].sum()),
                             below_by_three_left=float(acc[(x<12)&(y<=gap-3)].sum()))
    return result

if __name__=='__main__':
    r.initialize()
    reflection=reflection_check()
    data=json.loads((HERE/'results.json').read_text());out=[]
    for row in sorted(data['rows'],key=lambda z:z['seed']):
        seed=row['seed'];pop=r.stream(seed,1).normal(0,.5,(r.POP,r.PARAM))
        for g in range(row['milestone']):pop,w,z=r.step(pop,seed,g,'ordinary',None)
        e=r.eval_policy(w,r.TEST,seed,999)
        same=e['finish_times']==row['baseline']['finish_times']
        v=r.eval_policy(w,r.TRAIN,seed,100+row['milestone']-1)
        assert same and v['hit_rate']==row['common_history'][-1]['success']
        out.append(dict(seed=seed,reproduced=same,train=summarize(v),test=summarize(e),
                        reflected_final={k:reflected_eval(a['weights'],seed) for k,a in row['arms'].items()}))
        print(seed,'gap1',out[-1]['train']['1']['wins'],'gap8',out[-1]['test']['8']['wins'])
    (HERE/'directional_audit.json').write_text(json.dumps(dict(reflection=reflection,prefix_coverage=prefix_coverage(),rows=out),indent=2))
