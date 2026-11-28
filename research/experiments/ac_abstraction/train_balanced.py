import argparse, hashlib, json, time, platform, subprocess, os
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from environment import graph,features,orbit_key,independent_step,step,GOALS,A
CAP=10
H=16
B=128
HIDDEN=128
LENS=np.repeat([2,3,4],4)
K=len(LENS)
COMMON=400
STEPS=1800
MODES=('primitive','random','frequency','endogenous')
SEEDS=(42,43,44,45)
ENV=None

def build_env():
    states,tr,dist=graph(CAP)
    f=features(states,CAP)
    keys={}
    split=np.zeros(len(states),bool)
    for i,s in enumerate(states):
        k=orbit_key(s)
        if k not in keys: keys[k]=int.from_bytes(hashlib.sha256(repr(k).encode()).digest()[:8],'little')%5==0
        split[i]=keys[k]
    train=[np.where((dist==d)&~split)[0] for d in range(2,7)]
    tests=[np.where((dist==d)&split)[0] for d in range(2,10)]
    assert all(len(x)>0 for x in train+tests)
    return states,tr,dist,f,train,tests

def init(rng,F):
    return dict(W=rng.normal(0,.04,(F,HIDDEN)).astype('f'),b=np.zeros(HIDDEN,'f'),
        V=rng.normal(0,.04,(HIDDEN,A+K)).astype('f'),c=np.zeros(A+K,'f'),
        O=np.zeros((K,4,A),'f'),P=np.zeros((A,A),'f'))

def softmax(q):
    e=np.exp(q-q.max(1,keepdims=True));return e/e.sum(1,keepdims=True)

def sample(p,rng):
    return np.minimum((rng.random(len(p))[:,None]>p.cumsum(1)).sum(1),p.shape[1]-1)

def choose_start(pool,rng,n):
    levels=rng.integers(len(pool),size=n)
    return np.array([rng.choice(pool[i]) for i in levels],np.int32)

def audit(states,tr,roots,actions,final):
    wins=np.where(final<len(GOALS))[0]
    for i in wins:
        s=states[roots[i]]
        for a in actions[i]:
            if a<0:break
            t=independent_step(s,int(a))
            if sum(map(len,t))<=CAP:s=t
        assert s in GOALS and s==states[final[i]]
    return len(wins)

def run_rollout(p,env,roots,rng,mode,lib,train=False,forced=None,counters=None,visited=None,allocate=False):
    states,tr,dist,f,*_=env
    n=len(roots); st=roots.copy(); hist=[]; tokens=np.full((n,H),-1,np.int16)
    pending=np.full((n,4),-1,np.int16); rem=np.zeros(n,np.int16)
    elapsed=np.zeros(n,np.int16); rows=np.arange(n); macroflag=np.zeros(n,bool)
    if forced is None:forced=np.zeros(n,bool)
    # Record only actual decisions, not padded evaluations. State/context fixed at chunk selection.
    for t in range(H):
        live=st>=len(GOALS)
        if visited is not None:visited[st]=True
        ids=np.where(live&(rem==0))[0]
        if len(ids):
            x=f[st[ids]]; h=np.tanh(x@p['W']+p['b']);logits=h@p['V']+p['c']; ln=H-t
            raw_base=logits[:,:A].copy()
            okay=np.broadcast_to((LENS<=ln)[None,:],(len(ids),K))&~forced[ids,None]&(mode!='primitive')
            if (train or allocate) and mode!='primitive':
                eligible=okay.any(1)
                # External random group allocation, not a learned selector.
                usemacro=(rng.random(len(ids))<.25)&eligible
                useprimitive=~usemacro
                if counters is not None:
                    counters['decisions']+=len(ids)
                    counters['eligible']+=int(eligible.sum())
                    counters['allocated']+=int(usemacro.sum())
                logits[:,:A]=np.where(useprimitive[:,None],logits[:,:A],-1e9)
                logits[:,A:]=np.where(okay&usemacro[:,None],logits[:,A:],-1e9)
            else:
                logits[:,A:]=np.where(okay,logits[:,A:],-1e9)
                if counters is not None:counters['decisions']+=len(ids)
            probs=softmax(logits);act=sample(probs,rng)
            if train:hist.append(('decision',ids,x,h,probs,act,None,None))
            simple=act<A; chunks=~simple
            ids_s=ids[simple]
            pending[ids_s,0]=act[simple];rem[ids_s]=1;macroflag[ids_s]=False
            if chunks.any():
                ri=ids[chunks];opt=act[chunks]-A;ll=LENS[opt]
                rem[ri]=ll;macroflag[ri]=True
                if counters is not None:
                    counters['chunks']+=len(ri);counters['planned_chunk_tokens']+=int(ll.sum())
                if mode=='endogenous':
                    xx=x[chunks];hh=h[chunks];base=raw_base[chunks]
                    prev=np.zeros(len(ri),np.int32)
                    for j in range(4):
                        m=ll>j; ri2=ri[m]; oo=opt[m];prev2=prev[m]
                        if not len(ri2):continue
                        z=base[m]+p['O'][oo,j]
                        if j:z=z+p['P'][prev2]
                        pr=softmax(z);aa=sample(pr,rng);pending[ri2,j]=aa
                        if train:hist.append(('token',ri2,xx[m],hh[m],pr,aa,(oo,j),prev2 if j else None))
                        prev[m]=aa
                else:pending[ri]=lib[opt]
                if counters is not None:
                    for k,idx in enumerate(ri):
                        key=str(int(opt[k]))+':'+','.join(map(str,pending[idx,:ll[k]].tolist()))
                        counters['programs'][key]+=1
        ids=np.where(live)[0]
        if not len(ids):break
        a=pending[ids,0].copy();assert np.all(a>=0)
        tokens[ids,t]=a;elapsed[ids]+=1;st[ids]=tr[st[ids],a]
        if counters is not None:counters['executed_chunk_tokens']+=int(macroflag[ids].sum())
        pending[ids,:-1]=pending[ids,1:];pending[ids,-1]=-1;rem[ids]-=1
    if visited is not None:visited[st]=True
    wins=st<len(GOALS); verified=audit(states,tr,roots,tokens,st)
    result=dict(hits=int(wins.sum()),verified=verified,actions=int(elapsed.sum()))
    if not train:return result,wins
    reward=wins.astype('f');adv=reward-reward.mean()
    g={k:np.zeros_like(v) for k,v in p.items()}
    if 0<verified<n:
        for kind,ids,x,h,prob,act,opt,prev in hist:
            score=-prob;score[np.arange(len(act)),act]+=1;score*=adv[ids,None]/n
            if kind=='decision':
                g['V']+=h.T@score;g['c']+=score.sum(0);dh=score@p['V'].T
            else:
                g['V'][:,:A]+=h.T@score;g['c'][:A]+=score.sum(0);dh=score@p['V'][:,:A].T
                oo,j=opt;np.add.at(g['O'],(oo,j),score)
                if prev is not None:np.add.at(g['P'],prev,score)
            dpre=dh*(1-h*h);g['W']+=x.T@dpre;g['b']+=dpre.sum(0)
    return result,g,tokens[wins]

def update(p,m,v,g,step):
    for k in p:
        m[k]*=.9;m[k]+=.1*g[k];v[k]*=.999;v[k]+=.001*g[k]*g[k]
        p[k]+=.003*(m[k]/(1-.9**step))/(np.sqrt(v[k]/(1-.999**step))+1e-8)

def make_library(counts,rng,mode):
    lib=np.full((K,4),-1,np.int16)
    for j,l in enumerate(LENS):
        cand=[a for a,b in counts[l].most_common(4)]
        same=(j%4)
        if mode=='frequency' and same<len(cand):lib[j,:l]=cand[same]
        else:lib[j,:l]=rng.integers(A,size=l)
    return lib

def hash_weights(p,m,v):
    return hashlib.sha256(b''.join(a.tobytes() for d in (p,m,v) for a in d.values())).hexdigest()

def evaluate(p,env,seed,mode,lib,visited):
    tests=env[-1]; rows=[]
    for d,pool in enumerate(tests,2):
        roots=np.random.default_rng(seed+1000*d).choice(pool,size=128,replace=len(pool)<128)
        off,offwins=run_rollout(p,env,roots,np.random.default_rng(seed+2000*d),'primitive',lib)
        on,onwins=run_rollout(p,env,roots,np.random.default_rng(seed+2000*d),mode,lib)
        allocated,allocatedwins=run_rollout(p,env,roots,np.random.default_rng(seed+2000*d),mode,lib,allocate=True)
        never=~visited[roots]
        rows.append(dict(depth=d,trials=len(roots),off=off,on=on,allocated=allocated,never_visited=int(never.sum()),off_never_hits=int((offwins&never).sum()),on_never_hits=int((onwins&never).sum())))
    return rows

def train_one(seed,mode,steps):
    env=ENV; f=env[3]; train=env[-2]
    initrng=np.random.default_rng(seed); p=init(initrng,f.shape[1]);m={k:np.zeros_like(a) for k,a in p.items()};v={k:np.zeros_like(a) for k,a in p.items()}
    # Per-update independent RNG streams; roots and primitive-forcing masks matched across arms.
    counts={i:Counter() for i in (2,3,4)}
    lib=np.full((K,4),-1,np.int16);records=[]; stats=Counter();cs=dict(chunks=0,planned_chunk_tokens=0,programs=Counter(),decisions=0,eligible=0,allocated=0,executed_chunk_tokens=0)
    started=time.monotonic();fork=None;visited=np.zeros(len(env[0]),bool)
    common=min(COMMON,steps//3)
    for i in range(steps+1):
        if i==common:
            fork=hash_weights(p,m,v)
            lib=make_library(counts,np.random.default_rng(seed+98765),mode)
        active_mode='primitive' if i<common else mode
        if i in (0,common,steps) or i%200==0:
            ev=evaluate(p,env,seed+5555,active_mode,lib,visited)
            records.append(dict(update=i,evaluation=ev,statistics=dict(stats)))
        if i==steps:break
        roots=choose_start(train,np.random.default_rng(seed*1000000+i),B)
        forced=np.arange(B)%2==0
        res,g,accepted=run_rollout(p,env,roots,np.random.default_rng(seed*2000000+i),active_mode,lib,True,forced,cs,visited)
        stats.update(res);stats['rollouts']+=B;stats['padded_primitive_slots']+=B*H
        stats['mixed_success_updates']+=int(0<res['hits']<B)
        if i<common:
            for a in accepted:
                a=a[a>=0]
                for l,c in counts.items():
                    c.update(tuple(x.tolist()) for x in np.lib.stride_tricks.sliding_window_view(a,l)) if len(a)>=l else None
        update(p,m,v,g,i+1)
    return dict(seed=seed,mode=mode,steps=steps,common=common,fork_hash=fork,records=records,final=stats,
        library=lib.tolist(),programs=cs['programs'].most_common(100),distinct_programs=len(cs['programs']),
        chunks=cs['chunks'],program_tokens=cs['planned_chunk_tokens'],decision_counts={k:int(cs[k]) for k in ('decisions','eligible','allocated','executed_chunk_tokens')},weights={k:x.tolist() for k,x in p.items()},
        visited_states=int(visited.sum()),elapsed=time.monotonic()-started,hardware=platform.platform(),commit=os.environ.get('SOURCE_COMMIT','unrecorded'))

def go(args):
    seed,mode,steps,out=args; result=train_one(seed,mode,steps)
    dest=Path(out)/f'{mode}-{seed}.json';dest.write_text(json.dumps(result));print(mode,seed,result['final'],'seconds',result['elapsed'],flush=True)

if __name__=='__main__':
    pa=argparse.ArgumentParser();pa.add_argument('--workers',type=int,default=1);pa.add_argument('--steps',type=int,default=STEPS);pa.add_argument('--out',required=True);pa.add_argument('--seeds',type=int,nargs='+',default=SEEDS);pa.add_argument('--modes',nargs='+',default=MODES);a=pa.parse_args()
    out=Path(a.out);out.mkdir(exist_ok=True,parents=True)
    ENV=build_env()
    states,tr,dist,f,train,tests=ENV
    meta=dict(cap=CAP,horizon=H,batch=B,hidden=HIDDEN,primitive_actions=A,steps=a.steps,seeds=a.seeds,modes=a.modes,
        graph_states=len(states),depth_counts=np.bincount(dist).tolist(),train=[len(x) for x in train],test=[len(x) for x in tests],
        graph_sha=hashlib.sha256(tr.tobytes()+dist.tobytes()).hexdigest())
    (out/'metadata.json').write_text(json.dumps(meta,indent=2));print(meta,flush=True)
    jobs=[(s,m,a.steps,a.out) for s in a.seeds for m in a.modes]
    if a.workers==1:
        for j in jobs:go(j)
    else:
        import multiprocessing as mp
        with ProcessPoolExecutor(max_workers=a.workers,mp_context=mp.get_context('fork')) as e:list(e.map(go,jobs))
