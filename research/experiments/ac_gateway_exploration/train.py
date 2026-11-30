"""Matched policy-temperature experiments on the released finite AC environment."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import sys, argparse, json, copy, time, hashlib, platform
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE/'baseline'
if not BASE.exists(): BASE=HERE.parent/'ac_barriers'
sys.path.insert(0,str(BASE))
import run as r

def probs(p,s,t,back=False):
    x=r.F[s].astype(np.float32); h=np.tanh(x@p.w[0]+p.w[1])
    logits=h@p.w[2]+p.w[3]
    logits=logits/t[:,None]
    logits[r.T[s]<0]=-1e9
    z=np.exp(logits-logits.max(1,keepdims=True)); q=z/z.sum(1,keepdims=True)
    return (q,x,h) if back else q

def gradient(p,ss,aa,adv,temp):
    n=len(ss); g=[np.zeros_like(w) for w in p.w]
    for j in range(0,n,4096):
        s,a,b,t=ss[j:j+4096],aa[j:j+4096],adv[j:j+4096],temp[j:j+4096]
        q,x,h=probs(p,s,t,True)
        z=-q; z[np.arange(len(a)),a]+=1
        z*=b[:,None]/n/t[:,None]
        g[2]+=h.T@z; g[3]+=z.sum(0)
        u=(z@p.w[2].T)*(1-h*h)
        g[0]+=x.T@u;g[1]+=u.sum(0)
    return g

def update(p,ss,aa,adv,temp):
    if np.all(temp==1):
        return p.train(ss,aa,adv)
    g=gradient(p,ss,aa,adv,temp)
    if not any(np.any(q!=0) for q in g):return False
    p.n+=1
    for i in range(4):
        p.m[i]=.9*p.m[i]+.1*g[i]
        p.v[i]=.999*p.v[i]+.001*g[i]*g[i]
        p.w[i]+=.008*(p.m[i]/(1-.9**p.n))/(np.sqrt(p.v[i]/(1-.999**p.n))+1e-8)
    return True

def rollout(p,roots,H,rng,temp_rng,arm):
    B=len(roots); S=np.full((H,B),-1,np.int32); AC=np.full((H,B),-1,np.int8)
    R=np.zeros((H,B),np.float32); Te=np.zeros((H,B),np.float32)
    state=roots.copy();won=np.zeros(B,bool)
    choice=rng.integers(1,size=B) # consume original rollout call
    tempvals=np.array([1,2,4],dtype=np.float32)
    if arm=='episode': et=temp_rng.choice(tempvals,size=B,p=[.5,.25,.25])
    for h in range(H):
        idx=np.flatnonzero(~won)
        if not len(idx):break
        cur=state[idx];S[h,idx]=cur
        if arm=='constant': t=np.full(len(idx),2,np.float32)
        elif arm=='episode': t=et[idx]
        elif arm=='step': t=temp_rng.choice(tempvals,size=len(idx),p=[.5,.25,.25])
        else: t=np.ones(len(idx),np.float32)
        Te[h,idx]=t
        q=p.probs(cur) if np.all(t==1) else probs(p,cur,t)
        a=r.sample(q,rng);assert np.all(r.T[cur,a]>=0)
        nxt=r.T[cur,a]; AC[h,idx]=a;state[idx]=nxt
        done=r.L[nxt]==2
        won[idx[done]]=True;R[h,idx[done]]=1.
    moves=0
    for i in np.flatnonzero(won):
        seq=AC[:,i][AC[:,i]>=0].tolist();moves+=len(seq)
        e=r.replay(r.ST[roots[i]],seq,r.CAP)
        assert r.length(e)==2 and e[0].lower()!=e[1].lower()
    return S,AC,R,Te,won,moves

def phase(p,archive,seed,start,end,arm,H=64,groups=8,group=32,switch=None, callback=None):
    rng=np.random.default_rng(seed+700003+start)
    temp_rng=np.random.default_rng(seed+1700003+start)
    roots_h=[t['root'] for t in r.BANK if t['split']=='train' and t['label']!='moderate']
    roots_m=[t['root'] for t in r.BANK if t['split']=='train' and t['label']=='moderate']
    totals=defaultdict(int);logs=[]
    for u in range(start,end):
        if u==switch and callback:callback(p,u)
        task_rng=np.random.default_rng(seed*100003+u)
        grp_roots=task_rng.choice(roots_h,groups//2).tolist()+task_rng.choice(roots_m,groups//2).tolist()
        roots=np.repeat(grp_roots,group).astype(np.int32)
        activearm=arm if switch is None or u<switch else 'ordinary'
        S,AC,rew,Te,won,moves=rollout(p,roots,H,rng,temp_rng,activearm)
        adv=np.zeros_like(rew); ret=np.cumsum(rew[::-1],axis=0)[::-1]
        for g in range(groups):
            sl=slice(g*group,(g+1)*group);v=ret[:,sl]
            adv[:,sl]=v-v.mean(axis=1,keepdims=True)
            if np.any(v[0]!=v[0,0]):totals['mixed_groups']+=1
        active=S>=0
        totals['updates']+=int(update(p,S[active],AC[active],adv[active],Te[active]))
        totals['padded_slots']+=H*len(roots);totals['active_calls']+=int(active.sum())
        totals['successes']+=int(won.sum());totals['replay_moves']+=moves
        totals['hard_root_success']+=int(won[:len(won)//2].sum())
        totals['moderate_root_success']+=int(won[len(won)//2:].sum())
        for t in (1,2,4):totals[f'temp{t}_slots']+=int((Te==t).sum())
        # Preserve original failure archive RNG consumption and updates: no restores.
        for i in np.flatnonzero(~won):
            dep=int(rng.integers(1,H))
            if S[dep,i]>=0:archive.put(int(roots[i]),int(S[dep,i]),AC[:dep,i].tolist(),rng)
        if (u+1)%100==0:logs.append({'update':u+1,**totals})
    return dict(totals),logs

def worker(arg):
    seed,out,pre,post,H,arms=arg; start=time.monotonic()
    p=r.Policy(seed); ar=r.Reservoir()
    a,alog=r.phase(p,ar,seed,0,pre,'ordinary',H)
    fork=p.digest()
    result=dict(seed=seed,pre=pre,post=post,H=H,common=a,common_log=alog,fork=fork,
                middle=r.evaluate([p],r.BANK,64,H,seed+555),arms={})
    p.save(out/f'seed{seed}-common.npz')
    for arm in arms:
        q=copy.deepcopy(p); ar2=copy.deepcopy(ar); assert q.digest()==fork
        def callback(policy,u):
            policy.save(out/f'seed{seed}-{arm}-switch.npz')
            interim.update(dict(switch_update=u,switch_eval=r.evaluate([policy],r.BANK,256,H,seed+888,keep=True)))
        interim={}
        switch=pre+post*2//3
        b,blog=phase(q,ar2,seed,pre,pre+post,arm,H,switch=switch,callback=callback)
        fin=r.evaluate([q],r.BANK,256,H,seed+888,keep=True)
        result['arms'][arm]={'totals':b,'log':blog,'evaluation':fin,'fork':fork,'final_digest':q.digest(),**interim}
        q.save(out/f'seed{seed}-{arm}.npz')
        (out/f'seed{seed}.json').write_text(json.dumps(result,indent=2))
    result['elapsed']=time.monotonic()-start
    (out/f'seed{seed}.json').write_text(json.dumps(result,indent=2))
    return seed,result['elapsed']

def init_graph():
    r.CAP=11;r.ST,r.T,r.L=r.graph(r.CAP);r.BANK,r.D,r.LOW=r.make_bank(r.ST,r.T,r.L,r.CAP);r.F=r.encode(r.ST)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--pre',type=int,default=600);ap.add_argument('--post',type=int,default=900);ap.add_argument('--horizon',type=int,default=64)
    ap.add_argument('--seeds',type=int,nargs='+',default=[42,43,44,45]);ap.add_argument('--workers',type=int,default=4)
    ap.add_argument('--arms',nargs='+',default=['ordinary','constant','episode','step'])
    args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    init_graph()
    (args.out/'bank.json').write_text(json.dumps({'cap':r.CAP,'size':len(r.ST),'tasks':r.BANK,'transition_sha256':hashlib.sha256(r.T.tobytes()).hexdigest(),'numpy':np.__version__,'platform':platform.platform()},indent=2))
    # local exact equivalence check: baseline phase and wrapper on same tiny run
    p=r.Policy(11);q=copy.deepcopy(p)
    a=r.Reservoir();b=r.Reservoir()
    x,_=r.phase(p,a,11,0,3,'ordinary',16,groups=2,group=8)
    y,_=phase(q,b,11,0,3,'ordinary',16,groups=2,group=8)
    assert p.digest()==q.digest(),(p.digest(),q.digest())
    assert a.data==b.data and a.seen==b.seen
    for k in ('updates','padded_slots','active_calls','successes','replay_moves','mixed_groups','hard_root_success','moderate_root_success'):
        assert x.get(k,0)==y.get(k,0),(k,x.get(k,0),y.get(k,0))
    # exact original phase uses groups//2 choice; group count 2 is okay for ordinary
    print('ordinary wrapper exact',p.digest(),flush=True)
    work=[(s,args.out,args.pre,args.post,args.horizon,args.arms) for s in args.seeds]
    if args.workers==1:
        for a in work: print(worker(a),flush=True)
    else:
        import multiprocessing as mp
        with ProcessPoolExecutor(args.workers,mp_context=mp.get_context('fork')) as ex:
            for res in ex.map(worker,work):print(res,flush=True)

if __name__=='__main__':main()
