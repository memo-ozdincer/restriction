import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import sys, pathlib, json, hashlib, argparse, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'ac_barriers'))
import run as r
from graph import graph,multi_dist
SRC=HERE.parent/'ac_barriers/results'
H=64
BANK=[]

def digest(ws): return hashlib.sha256(b''.join(x.tobytes() for x in ws)).hexdigest()
def load(seed,arm):
    with np.load(SRC/f'seed{seed}-{arm}.npz') as z: return [z[f'w{i}'] for i in range(4)]
def policy(w):
    p=r.Policy(0);p.w=[np.array(v,dtype=np.float32) for v in w];return p
def weights_add(w,d,s):return [np.asarray(x+s*y,np.float32) for x,y in zip(w,d)]
def prep():
    global BANK
    r.CAP=11;r.ST,r.T,r.L=graph(11);r.F=r.encode(r.ST)
    b=json.loads((SRC/'bank.json').read_text())
    assert hashlib.sha256(r.T.tobytes()).hexdigest()==b['transition_sha256']
    BANK=b['tasks'];r.LOW=multi_dist(r.T,np.flatnonzero(r.L==2),r.L<=10)

class Temperature:
    def __init__(self,p,t):self.p=p;self.t=t
    def probs(self,s):
        x=self.p.probs(s).astype('f8')
        x=x**(1/self.t);return x/x.sum(axis=1,keepdims=True)

def rollout(models,bank,n,seed,mode='episode',keep=False):
    roots=np.repeat([t['root'] for t in bank],n).astype(np.int32)
    states=roots.copy();B=len(roots);N=len(models)
    rng=np.random.default_rng(seed);sel=np.random.default_rng(seed+500000)
    choice=sel.integers(N,size=B);won=np.zeros(B,bool);esc=r.LOW[states]>=0
    hit=np.zeros(B,bool); calls=np.zeros(B,np.int32);A=np.full((H,B),-1,np.int8)
    seen=[]
    for t in range(H):
        # Common action RNG indexed by episode and time, independent of choice stream.
        u=rng.random(B)
        active=np.flatnonzero(~won)
        if not len(active):break
        if keep:seen.append(states[active].copy())
        if mode=='step':choice=sel.integers(N,size=B)
        prob=np.zeros((len(active),12),np.float64)
        for k,m in enumerate(models):
            loc=np.flatnonzero(choice[active]==k)
            if len(loc):prob[loc]=m.probs(states[active[loc]])
        c=prob.cumsum(1)
        act=(c<u[active,None]*c[:,-1:]).sum(1)
        assert np.all(r.T[states[active],act]>=0)
        nxt=r.T[states[active],act]
        A[t,active]=act;states[active]=nxt;calls[active]+=1
        hit[active]|=r.L[nxt]>=11;esc[active]|=r.LOW[nxt]>=0;won[active]|=r.L[nxt]==2
    for i in np.flatnonzero(won):
        ep=r.replay(r.ST[roots[i]],A[:,i][A[:,i]>=0].tolist(),11)
        assert len(ep[0])+len(ep[1])==2 and ep[0].lower()!=ep[1].lower()
    rows=[]
    for i,t in enumerate(bank):
        sl=slice(i*n,(i+1)*n)
        rows.append(dict(root=t['root'],label=t['label'],split=t['split'],n=n,wins=int(won[sl].sum()),entries=int(esc[sl].sum()),wins_entry=int((won[sl]&esc[sl]).sum()),hit11=int(hit[sl].sum()),calls=int(calls[sl].sum())))
    return rows,np.concatenate(seen) if seen else None

def KL(base,others,s):
    a=base.probs(s).astype('f8')
    def kl(q):
        q=q.probs(s).astype('f8')
        return np.sum(np.where(a>0,a*(np.log(np.maximum(a,1e-40))-np.log(np.maximum(q,1e-40))),0),1).mean()
    return float(np.mean([kl(q) for q in others]))
def norm(d):return float(np.sqrt(sum(np.sum(x.astype('f8')**2) for x in d)))
def dir_pool(w,rng,n=8,relative=None):
    dirs=[]
    for i in range(n):
        d=[rng.normal(size=x.shape).astype('f') for x in w]
        if relative is None:
            scales=[max(float(np.sqrt(np.mean(x*x))),1e-3)*np.sqrt(x.size) for x in w]
        else:scales=relative
        d=[x*(s/max(np.linalg.norm(x),1e-20)) for s,x in zip(scales,d)]
        dirs += [d,[-x for x in d]]
    return dirs
def calibrate(w,base,dirs,states,target):
    lo,hi=0.,1.
    def get(s):return [policy(weights_add(w,d,s)) for d in dirs]
    while KL(base,get(hi),states)<target and hi<16:hi*=2
    for _ in range(12):
        mid=(lo+hi)/2
        if KL(base,get(mid),states)<target:lo=mid
        else:hi=mid
    s=(lo+hi)/2;return s,get(s)

def summarize(rows):return sum(r['wins'] for r in rows)
def worker(seed):
    begin=time.monotonic();train=[x for x in BANK if x['split']=='train'];test=[x for x in BANK if x['split']=='test']
    w=load(seed,'ordinary');common=load(seed,'common');base=policy(w)
    _,s=rollout([base],train,8,10000+seed,keep=True)
    rng=np.random.default_rng(seed+41000)
    states=rng.choice(s,size=512,replace=len(s)<512)
    dirs=dir_pool(w,rng)
    records={'seed':seed,'base_hash':digest(w),'common_hash':digest(common),'modes':[],'selection':[]}
    baseline, _=rollout([base],BANK,128,100000+seed)
    records['modes'].append(dict(mode='ordinary',KL=0,rows=baseline))
    for t in [1.25,1.75]:
        models=[Temperature(base,t)]
        rows,_=rollout(models,BANK,128,100000+seed)
        records['modes'].append(dict(mode=f'temperature_{t}',KL=KL(base,models,states),rows=rows))
    for target in [.10,.50]:
        a,pool=calibrate(w,base,dirs,states,target)
        for mode in ['episode','step']:
            rows,_=rollout(pool,BANK,128,100000+seed,mode)
            records['modes'].append(dict(mode=f'noise_{target}_{mode}',scale=a,KL=KL(base,pool,states),norms=[norm([x-y for x,y in zip(p.w,w)]) for p in pool],rows=rows))
        # Select independently of test data on train bank only, compare same training
        # budget result to base; selected final evaluation draws independent actions.
        candidates=[base]+pool
        tr=[rollout([p],train,32,810000+seed)[0] for p in candidates]
        scores=list(map(summarize,tr));best=int(np.argmax(scores))
        rows,_=rollout([candidates[best]],test,128,820000+seed)
        ordinary,_=rollout([base],test,128,820000+seed)
        records['selection'].append(dict(target=target,best=best,scores=scores,training_calls=sum(sum(x['calls'] for x in rr) for rr in tr),training_padded=len(candidates)*len(train)*32*H,selected=rows,ordinary=ordinary))
    delta=[y-x for x,y in zip(w,common)]
    for frac in [.25,.50]:
        p=policy(weights_add(w,delta,frac));pool=[policy(weights_add(w,d,frac)) for d in dir_pool(w,rng,relative=[np.linalg.norm(x) for x in delta])]
        rows,_=rollout([p],BANK,128,100000+seed)
        records['modes'].append(dict(mode=f'rollback_{frac}',KL=KL(base,[p],states),norm=frac*norm(delta),rows=rows))
        for mode in ['episode','step']:
            rows,_=rollout(pool,BANK,128,100000+seed,mode)
            records['modes'].append(dict(mode=f'rollback_norm_random_{frac}_{mode}',KL=KL(base,pool,states),norm=frac*norm(delta),rows=rows))
    records['seconds']=time.monotonic()-begin
    output=HERE/'results';output.mkdir(exist_ok=True);(output/f'seed{seed}.json').write_text(json.dumps(records,indent=2))
    print(seed,records['seconds'],flush=True)

if __name__=='__main__':
    pa=argparse.ArgumentParser();pa.add_argument('--seeds',type=int,nargs='+',default=[42,43,44,45]);pa.add_argument('--workers',type=int,default=4);a=pa.parse_args()
    prep()
    with ProcessPoolExecutor(max_workers=a.workers,mp_context=mp.get_context('fork')) as pool:list(pool.map(worker,a.seeds))
