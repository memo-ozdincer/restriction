import experiment as e
import numpy as np
from scipy import sparse
import json,time,pathlib
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
class Mixture:
    def __init__(self,base,common,t):self.base=base;self.common=common;self.t=t
    def probs(self,s):return (1-self.t)*self.base.probs(s)+self.t*self.common.probs(s)

def calibrate_simple(base,states,target,fn,lo,hi):
    for _ in range(20):
        mid=(lo+hi)/2
        if e.KL(base,[fn(mid)],states)<target:lo=mid
        else:hi=mid
    return (lo+hi)/2

def exact(models):
    r=e.r;N=len(r.ST);H=e.H
    probs=[]
    for i in range(0,N,8192):
        ids=np.arange(i,min(N,i+8192))
        a=np.mean([m.probs(ids).astype('f8') for m in models],axis=0)
        a/=a.sum(1,keepdims=True)
        probs.append(a)
    p=np.concatenate(probs);v=r.T>=0
    assert np.all(p[~v]==0)
    rows=np.repeat(np.arange(N),12).reshape(N,12)[v]
    transition=sparse.csr_matrix((p[v],(rows,r.T[v])),shape=(N,N))
    goal=r.L==2;low=r.LOW>=0
    success=goal.astype('f8');entry=low.astype('f8')
    for _ in range(H):
        success=transition@success;success[goal]=1
        entry=transition@entry;entry[low]=1
    return [dict(root=t['root'],label=t['label'],split=t['split'],success=float(success[t['root']]),entry=float(entry[t['root']]),conditional=float(success[t['root']]/entry[t['root']]) if entry[t['root']]>0 else 0) for t in e.BANK]

def worker(seed):
    train=[t for t in e.BANK if t['split']=='train'];test=[t for t in e.BANK if t['split']=='test']
    w=e.load(seed,'ordinary');common=e.load(seed,'common');base=e.policy(w)
    _,s=e.rollout([base],train,8,10000+seed,keep=True)
    rng=np.random.default_rng(seed+41000)
    states=rng.choice(s,size=512,replace=len(s)<512)
    d=[y-x for x,y in zip(w,common)];back=e.policy(e.weights_add(w,d,.25));forward=e.policy(e.weights_add(w,d,-.25))
    target=e.KL(base,[back],states)
    dirs=e.dir_pool(w,np.random.default_rng(seed+91000),relative=[np.linalg.norm(x) for x in d])
    sc,pool=e.calibrate(w,base,dirs,states,target)
    temp=calibrate_simple(base,states,target,lambda t:e.Temperature(base,t),1.,4.)
    mix=calibrate_simple(base,states,target,lambda t:Mixture(base,e.policy(common),t),0.,1.)
    records={'seed':seed,'target':target,'temp':temp,'mix':mix,'random_scale':sc,'modes':[]}
    for name,models in [('ordinary',[base]),('rollback',[back]),('forward',[forward]),('matched_temp',[e.Temperature(base,temp)]),('policy_mix',[Mixture(base,e.policy(common),mix)]),('matched_random_step',pool)]:
        t0=time.monotonic();rows=exact(models)
        records['modes'].append(dict(mode=name,KL=e.KL(base,models,states),rows=rows,seconds=time.monotonic()-t0))
    # Episode-fixed mixture exact values average of each candidate full stationary Markov chain.
    accum={}
    for model in pool:
        for row in exact([model]):
            q=accum.setdefault(row['root'],dict(root=row['root'],label=row['label'],split=row['split'],success=0.,entry=0.))
            q['success']+=row['success']/len(pool);q['entry']+=row['entry']/len(pool)
    rows=list(accum.values())
    for q in rows:q['conditional']=q['success']/q['entry'] if q['entry'] else 0.
    records['modes'].append(dict(mode='matched_random_episode',KL=e.KL(base,pool,states),rows=rows))
    p=e.HERE/'results';(p/f'followup{seed}.json').write_text(json.dumps(records,indent=2));print(seed,flush=True)
if __name__=='__main__':
    e.prep()
    with ProcessPoolExecutor(max_workers=4,mp_context=mp.get_context('fork')) as p:list(p.map(worker,[42,43,44,45]))
