#!/usr/bin/env python3
"""Native 2x3 sliding puzzle, recurrent terminal-only NumPy REINFORCE."""
import argparse, collections, hashlib, json, math, time
from pathlib import Path
import numpy as np

MODES=('fixed','noise10','noise30','logit')
H,W=2,3
DIRS=((-1,0),(1,0),(0,-1),(0,1))

def grid(h,w):
    n=h*w
    idx=np.zeros((n,4),np.int64); legal=np.zeros((n,4),bool)
    for i in range(n):
        r,c=divmod(i,w)
        for a,(dr,dc) in enumerate(DIRS):
            if 0<=r+dr<h and 0<=c+dc<w:
                idx[i,a]=(r+dr)*w+c+dc;legal[i,a]=True
    return idx,legal

def goal(h,w):
    return tuple(range(1,h*w))+(0,)

def move_tuple(s,a,h,w):
    i=s.index(0);r,c=divmod(i,w);dr,dc=DIRS[a]
    r+=dr;c+=dc
    if not (0<=r<h and 0<=c<w):raise ValueError('illegal move')
    j=r*w+c;out=list(s);out[i],out[j]=out[j],out[i]
    return tuple(out)

def enumerate_states(h,w):
    solved=goal(h,w);states=[solved];index={solved:0};dist=[0];q=0
    while q<len(states):
        s=states[q]
        for a in range(4):
            try: t=move_tuple(s,a,h,w)
            except ValueError: continue
            if t not in index:
                index[t]=len(states);states.append(t);dist.append(dist[q]+1)
        q+=1
    next_id=np.zeros((len(states),4),np.int64);legal=np.zeros_like(next_id,bool)
    for i,s in enumerate(states):
        for a in range(4):
            try: t=move_tuple(s,a,h,w)
            except ValueError: continue
            next_id[i,a]=index[t];legal[i,a]=True
    return np.array(states),np.array(dist),next_id,legal

def features(states,h,w):
    n=h*w; pos=np.arange(n); target=(states-1)%n
    r,c=pos//w,pos%w
    # displacement is signed target coordinate minus current coordinate.
    # Blank is distinguished; its target coordinates are also public.
    x=np.empty((len(states),n,6),'f')
    x[:,:,0]=1;x[:,:,1]=(states==0);x[:,:,2]=(target//w-r)/(max(1,h-1));x[:,:,3]=(target%w-c)/(max(1,w-1))
    x[:,:,4]=r/max(1,h-1);x[:,:,5]=c/max(1,w-1)
    return x

def init(rng,c):
    return {'self':rng.normal(0,.3/math.sqrt(c),(c,c)).astype('f'),
            'near':rng.normal(0,.3/math.sqrt(4*c),(4,c,c)).astype('f'),
            'obs':rng.normal(0,.4,(6,c)).astype('f'),'bias':np.zeros(c,'f'),
            'out':rng.normal(0,.3/math.sqrt(c),(c,4)).astype('f'),'ob':np.zeros(4,'f')}

def forward(w,x,blanks,idx,valid,ticks,noise=None,cache=False,logit_noise=None):
    B,N,_=x.shape; C=len(w['bias']);h=np.zeros((B,N,C),'f');bx=x@w['obs']+w['bias'];records=[]
    for t in range(ticks):
        prev=h;near=prev[:,idx,:]*valid[None,:,:,None]
        raw=prev@w['self']+bx
        for a in range(4):raw+=near[:,:,a]@w['near'][a]
        z=np.tanh(raw)
        if cache:records.append((prev,near,z))
        h=z if noise is None else z+noise[t]
    bh=h[np.arange(B),blanks];logit=bh@w['out']+w['ob']
    if logit_noise is not None:logit+=logit_noise
    legal=valid[blanks];p=np.exp(np.where(legal,logit,-1e9)-np.max(np.where(legal,logit,-1e9),axis=1,keepdims=True))*legal
    p/=p.sum(axis=1,keepdims=True)
    return p,logit,(records,x,blanks,bh,idx,valid)

def backward(w,ca,dl):
    records,x,blanks,bh,idx,valid=ca; C=len(w['bias']);g={k:np.zeros_like(v) for k,v in w.items()}
    g['out']=bh.T@dl;g['ob']=dl.sum(0)
    dh=np.zeros((len(x),x.shape[1],C),'f');dh[np.arange(len(x)),blanks]=dl@w['out'].T
    for prev,near,z in reversed(records):
        raw=dh*(1-z*z);flat=raw.reshape(-1,C);g['self']+=prev.reshape(-1,C).T@flat
        g['obs']+=x.reshape(-1,6).T@flat;g['bias']+=flat.sum(0)
        dh=raw@w['self'].T
        # reverse directional lookup, opposite direction table; same grid.
        for a in range(4):
            g['near'][a]+=near[:,:,a].reshape(-1,C).T@flat
            rev=a^1
            dh+=(raw[:,idx[:,rev]]@w['near'][a].T)*valid[None,:,rev,None]
    return g

def update(w,m,v,g,t,lr):
    gn=math.sqrt(sum(float(np.sum(q*q)) for q in g.values()));scale=min(1.,1/max(gn,1e-12))
    for k in w:
        grad=g[k]*scale;m[k]=.9*m[k]+.1*grad;v[k]=.999*v[k]+.001*grad*grad
        w[k]-=lr*m[k]/(1-.9**t)/(np.sqrt(v[k]/(1-.999**t))+1e-8)
    return gn

def sample_actions(p,u):
    cdf=np.cumsum(p,axis=1,dtype=np.float64)
    return (u[:,None]*cdf[:,-1:]>=cdf).sum(1)

def make_env():
    states,d,ns,ok=enumerate_states(H,W);idx,val=grid(H,W)
    return states,d,ns,ok,features(states,H,W),np.argmin(states,axis=1),idx,val

def calibrate(w,env,rng):
    states,d,ns,ok,x,bl,idx,val=env
    rows=np.repeat(np.flatnonzero((d>0)&(d<=6)),4)
    noise=rng.standard_normal((6,len(rows),H*W,len(w['bias'])),dtype=np.float32)*.1
    p,a,_=forward(w,x[rows],bl[rows],idx,val,6)
    p,b,_=forward(w,x[rows],bl[rows],idx,val,6,noise)
    # Pairwise legal action logit differences, invariant to common offset.
    dif=(b-a);diff_center=dif-(dif*ok[rows]).sum(1,keepdims=True)/ok[rows].sum(1,keepdims=True)
    # iid Gaussian noise on legal logits has mean centered variance sigma²*(k-1)/k.
    return float(np.sqrt((diff_center**2*ok[rows]).sum()/np.sum(ok[rows].sum(1)-1)))

def trainbatch(w,env,roots,groups,mode,arng,nrng,horizon,logsigma):
    states,d,ns,ok,x,bl,idx,val=env
    roots=np.repeat(roots,groups);pos=roots.copy();B=len(pos);done=pos==0;steps=[];records=[]
    for _ in range(horizon):
        eps=nrng.standard_normal((6,B,H*W,len(w['bias'])),dtype=np.float32)
        logit_e=nrng.standard_normal((B,4),dtype=np.float32)
        noise=eps*({'noise10':.1,'noise30':.3}[mode]) if mode in ('noise10','noise30') else None
        p,_,ca=forward(w,x[pos],bl[pos],idx,val,6,noise,True,logit_e*logsigma if mode=='logit' else None)
        a=sample_actions(p,arng.random(B));assert np.all(ok[pos,a])
        records.append((p,a,~done,ca));steps.append(a)
        pos=np.where(done,0,ns[pos,a]);done|=pos==0
    # Independent primitive tuple replay for every episode.
    wins=[]
    for start,aa in zip(roots,np.stack(steps,axis=1)):
        s=tuple(states[start])
        for a in aa:
            if s==goal(H,W):break
            s=move_tuple(s,int(a),H,W)
        wins.append(int(s==goal(H,W)))
    wins=np.array(wins);assert np.array_equal(wins,done)
    scores=wins.reshape(-1,groups);adv=(scores-scores.mean(1,keepdims=True)).reshape(-1).astype('f')
    g={k:np.zeros_like(v) for k,v in w.items()};active=0
    for p,a,act,ca in records:
        dl=p.copy();dl[np.arange(B),a]-=1;dl*=adv[:,None]*act[:,None]/B
        part=backward(w,ca,dl);active+=int(act.sum())
        for k in g:g[k]+=part[k]
    return g,{'episodes':B,'wins':int(wins.sum()),'active_actions':active,'padded_actions':B*horizon,'forward_ticks':6*B*horizon,'backward_ticks':6*B*horizon,
              'mixed':int(np.sum((scores.sum(1)>0)&(scores.sum(1)<groups)))}

def evaluate(w,env,ticks=(3,6,9,12,18),horizons=(12,24)):
    states,d,ns,ok,x,bl,idx,val=env
    out={}
    for t in ticks:
        p,_,_=forward(w,x,bl,idx,val,t)
        p=p.astype(np.float64);p/=p.sum(1,keepdims=True)
        # Probability of hitting goal by kth move, exact absorbing-state DP.
        v=np.zeros(len(states));v[0]=1
        for k in range(1,max(horizons)+1):
            v=(p*v[ns]).sum(1);v[0]=1
            if k in horizons:
                out[f'{t}-{k}']={f'{lo}-{hi}':float(v[(d>=lo)&(d<=hi)].mean()) for lo,hi in ((1,6),(7,12),(13,21))}
                out[f'{t}-{k}']['by_distance']=[float(v[d==j].mean()) for j in range(1,int(d.max())+1)]
    return out

def hash_state(w,m,v):
    return hashlib.sha256(b''.join(z.tobytes() for d in (w,m,v) for z in d.values())).hexdigest()

def train(a):
    start=time.monotonic();env=make_env();d=env[1];pools=[np.flatnonzero(d==j) for j in range(1,7)]
    wrng=np.random.default_rng(a.seed);trng=np.random.default_rng(a.seed+10000);arng=np.random.default_rng(a.seed+20000);nrng=np.random.default_rng(a.seed+30000)
    w=init(wrng,a.channels);m={k:np.zeros_like(v) for k,v in w.items()};v={k:np.zeros_like(z) for k,z in w.items()}
    initial=hash_state(w,m,v);fork=None;logsigma=0;hist=[];tot={k:0 for k in ('episodes','wins','active_actions','padded_actions','forward_ticks','backward_ticks','mixed')}
    for j in range(1,a.updates+1):
        roots=np.array([trng.choice(pools[i]) for i in trng.integers(6,size=a.batch)])
        mode='fixed' if j<=a.prefix else a.mode
        g,s=trainbatch(w,env,roots,a.groups,mode,arng,nrng,a.horizon,logsigma);gn=update(w,m,v,g,j,a.lr)
        for k,z in s.items():tot[k]+=z
        if j==a.prefix:
            fork=hash_state(w,m,v);logsigma=calibrate(w,env,np.random.default_rng(a.seed+40000))
        if j in (a.prefix,a.updates) or j%100==0:
            hist.append(dict(update=j,eval=evaluate(w,env,(6,),(12,24)),grad_norm=gn,tot=dict(tot)))
    out=dict(config=vars(a),initial_hash=initial,fork_hash=fork,calibrated_logit_sigma=logsigma,counts=tot,history=hist,
             eval=evaluate(w,env),weights={k:z.tolist() for k,z in w.items()},seconds=time.monotonic()-start)
    path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(out,indent=2)+'\n')
    print(a.seed,a.mode,round(out['seconds'],2),out['eval']['6-12'],flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--out',required=True)
    p.add_argument('--updates',type=int,default=1000);p.add_argument('--prefix',type=int,default=400);p.add_argument('--batch',type=int,default=16);p.add_argument('--groups',type=int,default=4);p.add_argument('--channels',type=int,default=10);p.add_argument('--lr',type=float,default=.003);p.add_argument('--horizon',type=int,default=12)
    a=p.parse_args();assert 0<a.prefix<a.updates;train(a)
if __name__=='__main__':main()
