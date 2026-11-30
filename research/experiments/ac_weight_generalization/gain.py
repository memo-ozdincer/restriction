import experiment as e
import followup as f
import numpy as np,json,time
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp

def transform(w,mu,g):
    a,b,c,d=w
    return [g*a,g*b+(1-g)*mu,c/g,d+(1-1/g)*(np.tanh(mu)@c)]
def anchor_test(w,mu,g):
    _,_,c,d=w;_,_,cc,dd=transform(w,mu,g)
    assert np.allclose(np.tanh(mu)@c+d,np.tanh(mu)@cc+dd,rtol=1e-5,atol=1e-5)
    assert np.allclose((1-np.tanh(mu)**2)[:,None]*c,g*(1-np.tanh(mu)**2)[:,None]*cc,rtol=1e-5,atol=1e-5)

def worker(seed):
    w=e.load(seed,'ordinary');old=e.load(seed,'common');p=e.policy(w)
    train=[t for t in e.BANK if t['split']=='train']
    _,s=e.rollout([p],train,8,10000+seed,keep=True)
    states=np.random.default_rng(seed+41000).choice(s,size=512,replace=len(s)<512)
    mu=(e.r.F[states].astype('f')@w[0]+w[1]).mean(0)
    target=e.KL(p,[e.policy(e.weights_add(w,[a-b for a,b in zip(old,w)],.25))],states)
    result=dict(seed=seed,target_KL=target,occupancy_mu=mu.tolist(),modes=[])
    for center,anchor in [('zero',np.zeros_like(mu)),('mean',mu)]:
        for side,sign in [('lower',-1),('higher',1)]:
            def fn(t):return e.policy(transform(w,anchor,np.exp(sign*t)))
            t=f.calibrate_simple(p,states,target,fn,0,np.log(8))
            g=np.exp(sign*t);anchor_test(w,anchor,g)
            model=fn(t);kl=e.KL(p,[model],states)
            result['modes'].append(dict(mode=center+'_'+side,gain=g,KL=kl,rows=f.exact([model])))
    (e.HERE/'results'/f'gain{seed}.json').write_text(json.dumps(result,indent=2));print(seed,flush=True)
if __name__=='__main__':
    e.prep()
    with ProcessPoolExecutor(max_workers=4,mp_context=mp.get_context('fork')) as p:list(p.map(worker,[42,43,44,45]))
