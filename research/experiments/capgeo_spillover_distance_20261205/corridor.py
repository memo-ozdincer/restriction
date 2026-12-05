#!/usr/bin/env python3
"""Small exact branch-planning puzzle and manual NumPy recurrent REINFORCE."""
from __future__ import annotations
import argparse, hashlib, json, math, os, platform, time
from dataclasses import dataclass
from pathlib import Path
import numpy as np

MODES=('fixed','variable','hidden_noise','logit_noise','interrupt','dropout')

@dataclass
class Board:
    adj: list
    root: int
    target: int
    options: dict
    leaves: tuple
    depth: int


def make_board(rng, depth=2, low=1, high=2, imbalanced=False):
    adj=[[] for _ in range(2**(depth+1)-1)]
    options={}
    leaves=tuple(range(2**depth-1,len(adj)))
    target=int(rng.choice(leaves))
    good=set()
    cursor=target
    while cursor:
        good.add(cursor); cursor=(cursor-1)//2
    for j in range(2**depth-1):
        paths=[]
        for child in (2*j+1,2*j+2):
            # Imbalanced split is diagnostic only, never train. Correct branches
            # are shorter than distracting corridors; goal-dependent diagnostic.
            length=int(rng.integers(low,high+1)) if not imbalanced else (low if child in good else high)
            prev=j; path=[]
            for step in range(length):
                if step==length-1: nxt=child
                else: nxt=len(adj); adj.append([])
                adj[prev].append(nxt);adj[nxt].append(prev);path.append(nxt);prev=nxt
            paths.append(path)
        if rng.integers(2): paths.reverse()
        options[j]=paths
    perm=rng.permutation(len(adj))
    adj2=[[] for _ in adj]
    for j,nbs in enumerate(adj): adj2[int(perm[j])]=[int(perm[n]) for n in nbs]
    opt2={int(perm[j]):[[int(perm[n]) for n in p] for p in paths] for j,paths in options.items()}
    return Board(adj2,int(perm[0]),int(perm[target]),opt2,tuple(int(perm[l]) for l in leaves),depth)


def explicit_replay(board, trace):
    """Independent verifier traverses actual primitive edges, not option endpoints."""
    seen={board.root}; pos=board.root
    for nxt in trace:
        if nxt not in board.adj[pos] or nxt in seen: return False
        seen.add(nxt); pos=nxt
    return pos==board.target and len(board.adj[pos])==1


def pack(boards):
    B=len(boards); N=max(len(b.adj) for b in boards)
    nb=np.zeros((B,N,3),np.int64); mask=np.zeros((B,N,3),np.float32)
    x=np.zeros((B,N,3),np.float32)
    for i,b in enumerate(boards):
        x[i,:len(b.adj),0]=1; x[i,b.target,1]=1
        for j,adj in enumerate(b.adj):
            nb[i,j,:len(adj)]=adj; mask[i,j,:len(adj)]=1
    return nb,mask,x


def gather(h,nb,mask):
    return (h[np.arange(h.shape[0])[:,None,None],nb]*mask[...,None]).sum(axis=2)


def init_params(rng,C):
    return {'self':rng.normal(0,.3/math.sqrt(C),(C,C)).astype('f'),
            'near':rng.normal(0,.3/math.sqrt(C),(C,C)).astype('f'),
            'obs':rng.normal(0,.4,(3,C)).astype('f'),
            'bias':np.zeros(C,'f'), 'out':rng.normal(0,.3/math.sqrt(C),C).astype('f')}


def forward(P,nb,mask,x,pos,candidates,ticks,cap,rng,mode='fixed',h0=None,cache=True,sigma=.1):
    B,N,_=x.shape; C=len(P['out']); rows=np.arange(B)
    x=x.copy(); x[rows,pos,2]=1
    valid=x[:,:,0,None]; h=np.zeros((B,N,C),'f') if h0 is None else h0.copy()
    bx=x@P['obs']+P['bias']; records=[]
    erased=0; noisy=0
    erase_tick=rng.integers(1,cap+1,B) if mode=='interrupt' else None
    # Interrupt uniformly among *active* ticks for fixed native arm.
    if mode=='interrupt': erase_tick=rng.integers(1,7,B)
    for t in range(1,cap+1):
        prev=h; near=gather(prev,nb,mask)
        z=np.tanh(prev@P['self']+near@P['near']+bx)*valid
        active=(ticks>=t)[:,None,None]
        mult=None; val=z
        if mode=='hidden_noise':
            val=z+rng.normal(0,sigma,z.shape).astype('f')*valid
            noisy+=int(np.sum(active*valid))*C
        if mode=='interrupt':
            # A single disturbed tick erases a random subset; no scaling/reconstruction.
            deleted=(rng.random(z.shape)<.2)&(erase_tick==t)[:,None,None]
            mult=(~deleted).astype('f');val=z*mult
            erased+=int(np.sum(deleted*active*valid))
        elif mode=='dropout':
            # Spread same expected erasures across six ticks; standard inverted dropout.
            deleted=rng.random(z.shape)<(.2/6)
            mult=(~deleted).astype('f')/(1-.2/6);val=z*mult
            erased+=int(np.sum(deleted*active*valid))
        h=np.where(active,val,prev)
        if cache: records.append((prev,near,z,active,mult))
    candidate_h=h[rows[:,None],candidates]
    logits=candidate_h@P['out']
    if mode=='logit_noise':
        # Approximate direct readout scale of independent tick noise, not exact
        # matched induced logit distribution through nonlinear recurrence.
        logits+=rng.normal(0,sigma*np.linalg.norm(P['out'])*math.sqrt(6),logits.shape).astype('f')
        noisy+=logits.size
    logits-=logits.max(axis=1,keepdims=True)
    pr=np.exp(logits);pr/=pr.sum(axis=1,keepdims=True)
    return pr,h,(records,x,valid,candidate_h,candidates,nb,mask),erased,noisy


def backward(P,cache,dlogit):
    records,x,valid,ch,candidates,nb,mask=cache
    B,N,_=x.shape;C=len(P['out']);rows=np.arange(B)
    g={k:np.zeros_like(v) for k,v in P.items()}
    g['out']=(ch*dlogit[:,:,None]).sum(axis=(0,1))
    dh=np.zeros((B,N,C),'f');dh[rows[:,None],candidates]+=dlogit[:,:,None]*P['out']
    for prev,near,z,active,mult in reversed(records):
        dz=dh*active
        if mult is not None:dz=dz*mult
        raw=dz*(1-z*z)*valid
        flat=raw.reshape(-1,C)
        g['self']+=prev.reshape(-1,C).T@flat
        g['near']+=near.reshape(-1,C).T@flat
        g['obs']+=x.reshape(-1,3).T@flat
        g['bias']+=flat.sum(axis=0)
        # The native adjacency is undirected; transpose equals forward gather.
        dh=dh*(~active)+raw@P['self'].T+gather(raw@P['near'].T,nb,mask)
    return g


def tick_schedule(rng,count,mode):
    if mode!='variable': return np.full(count,6,np.int64)
    assert count%2==0
    half=rng.integers(2,11,count//2); out=np.concatenate((half,12-half))
    rng.shuffle(out); assert out.sum()==6*count
    return out


def update(P,m,v,g,index,lr):
    norm=math.sqrt(sum(float(np.sum(z*z)) for z in g.values())); scale=min(1.,1/max(norm,1e-12))
    for k in P:
        grad=g[k]*scale;m[k]=.9*m[k]+.1*grad;v[k]=.999*v[k]+.001*grad*grad
        P[k]-=lr*(m[k]/(1-.9**index))/(np.sqrt(v[k]/(1-.999**index))+1e-8)
    return norm


def weighted_training_batch(P,boards,groups,action_rng,perturb_rng,mode):
    # All corridors always reach a leaf after exactly depth decisions, even failures.
    B0=len(boards);bs=[b for b in boards for _ in range(groups)];B=len(bs);rows=np.arange(B)
    nb,mask,x=pack(bs);pos=np.array([b.root for b in bs]);traces=[[] for _ in bs]
    decisions=[]; active=padded=noisy=erased=0
    for _ in range(boards[0].depth):
        candidates=np.array([[p[0] for p in b.options[int(j)]] for b,j in zip(bs,pos)])
        ticks=tick_schedule(perturb_rng,B,mode)
        pr,_,ca,e,n=forward(P,nb,mask,x,pos,candidates,ticks,10,perturb_rng,mode)
        act=(action_rng.random(B)>=pr[:,0]).astype(int)
        decisions.append((pr,act,ca))
        active+=int(ticks.sum());padded+=10*B;noisy+=n;erased+=e
        for i,(b,j,a) in enumerate(zip(bs,pos,act)):
            path=b.options[int(j)][int(a)];traces[i].extend(path);pos[i]=path[-1]
    rewards=np.array([int(j==b.target) for b,j in zip(bs,pos)],dtype='f')
    verified=np.array([explicit_replay(b,tr) for b,tr in zip(bs,traces)])
    assert np.array_equal(rewards.astype(bool),verified)
    r=rewards.reshape(B0,groups); adv=(r-r.mean(axis=1,keepdims=True)).reshape(-1)
    # Centered terminal REINFORCE, no path or progress reward.
    g={k:np.zeros_like(v) for k,v in P.items()}
    for pr,act,ca in decisions:
        dl=pr.copy();dl[rows,act]-=1;dl*=adv[:,None]/B
        part=backward(P,ca,dl)
        for k in g:g[k]+=part[k]
    return g,{'wins':int(rewards.sum()),'attempts':B,'mixed':int(np.sum((r.sum(axis=1)>0)&(r.sum(axis=1)<groups))),
              'active_ticks':active,'padded_ticks':padded,'erased':erased,'noisy':noisy,'primitive_moves':sum(map(len,traces))}


def true_next(b,pos):
    """Diagnostic exact target branch, unavailable to training."""
    for k,path in enumerate(b.options[pos]):
        frontier=[(path[-1],pos)];visited={pos,*path[:-1]}
        while frontier:
            j,_=frontier.pop()
            if j in visited:continue
            visited.add(j)
            if j==b.target:return k
            frontier.extend((n,j) for n in b.adj[j] if n not in visited)
    raise AssertionError('target not below diagnostic node')


def evaluate(P,boards,ticks,seed=123,chunk=32):
    rng=np.random.default_rng(seed);all_probs=[];wins=0;total=0;first_prob=[]
    for start in range(0,len(boards),chunk):
        bs=boards[start:start+chunk];B=len(bs);rows=np.arange(B);nb,mask,x=pack(bs)
        pos=np.array([b.root for b in bs]);prob=np.ones(B);sampos=pos.copy();traces=[[] for _ in bs]
        for d in range(bs[0].depth):
            cand=np.array([[p[0] for p in b.options[int(j)]] for b,j in zip(bs,pos)])
            correct=np.array([true_next(b,int(j)) for b,j in zip(bs,pos)])
            pr,_,_,_,_=forward(P,nb,mask,x,pos,cand,np.full(B,ticks),ticks,rng,cache=False)
            if d==0:first_prob.extend(pr[rows,correct].tolist())
            prob*=pr[rows,correct]
            pos=np.array([b.options[int(j)][a][-1] for b,j,a in zip(bs,pos,correct)])
            # Independent sampled trajectories; do not condition on successful prefixes.
            sc=np.array([[p[0] for p in b.options[int(j)]] for b,j in zip(bs,sampos)])
            spr,_,_,_,_=forward(P,nb,mask,x,sampos,sc,np.full(B,ticks),ticks,rng,cache=False)
            ac=(rng.random(B)>=spr[:,0]).astype(int)
            for i,(b,j,a) in enumerate(zip(bs,sampos,ac)):
                path=b.options[int(j)][a];traces[i].extend(path);sampos[i]=path[-1]
        assert all(j==b.target for b,j in zip(bs,pos))
        vv=[explicit_replay(b,tr) for b,tr in zip(bs,traces)]
        assert vv==[j==b.target for b,j in zip(bs,sampos)]
        wins+=sum(vv);total+=B;all_probs.extend(prob.tolist())
    return {'wins':wins,'total':total,'exact_mean_success':float(np.mean(all_probs)),
            'mean_first_correct':float(np.mean(first_prob))}


def diagnostics(P,boards,initial_ticks=6):
    """Post-hoc goal sensitivity and stale-goal recovery (no training signal)."""
    rng=np.random.default_rng(719);nb,mask,x=pack(boards);B=len(boards);rows=np.arange(B)
    pos=np.array([b.root for b in boards]);cand=np.array([[p[0] for p in b.options[b.root]] for b in boards])
    true=np.array([true_next(b,b.root) for b in boards]);xalt=x.copy();oldtargets=[];dist=[]
    for i,b in enumerate(boards):
        # alternative target opposite first branch, select uniformly by baseline seed
        choices=[]
        for leaf in b.leaves:
            bb=Board(b.adj,b.root,leaf,b.options,b.leaves,b.depth)
            if true_next(bb,b.root)!=true[i]:choices.append(leaf)
        target=int(rng.choice(choices));oldtargets.append(target)
        xalt[i,b.target,1]=0;xalt[i,target,1]=1
        dd={b.target:0};front=[b.target]
        for j in front:
            for k in b.adj[j]:
                if k not in dd:dd[k]=dd[j]+1;front.append(k)
        dd2={target:0};front=[target]
        for j in front:
            for k in b.adj[j]:
                if k not in dd2:dd2[k]=dd2[j]+1;front.append(k)
        dist.append([min(dd[j],dd2[j]) for j in range(len(b.adj))])
    _,oldh,_,_,_=forward(P,nb,mask,xalt,pos,cand,np.full(B,initial_ticks),initial_ticks,rng,cache=False)
    out={}
    for ticks in (1,3,6,9,12,18):
        p,h,_,_,_=forward(P,nb,mask,x,pos,cand,np.full(B,ticks),ticks,rng,cache=False)
        _,alt,_,_,_=forward(P,nb,mask,xalt,pos,cand,np.full(B,ticks),ticks,rng,cache=False)
        stale,_,_,_,_=forward(P,nb,mask,x,pos,cand,np.full(B,ticks),ticks,rng,h0=oldh,cache=False)
        buckets={}
        for i,dd in enumerate(dist):
            for j,d in enumerate(dd):buckets.setdefault(d,[]).append(float(np.linalg.norm(h[i,j]-alt[i,j])))
        out[str(ticks)]={'fresh_correct':float(p[rows,true].mean()),'stale_correct':float(stale[rows,true].mean()),
                       'goal_sensitivity_by_distance':{str(k):[float(np.mean(v)),len(v)] for k,v in sorted(buckets.items())}}
    return out


def bank(seed,n,depth,low,high,imbalanced=False):
    rng=np.random.default_rng(seed);return [make_board(rng,depth,low,high,imbalanced) for _ in range(n)]


def run(args):
    t0=time.time();P=init_params(np.random.default_rng(args.seed),args.channels)
    init_hash=hashlib.sha256(b''.join(v.tobytes() for v in P.values())).hexdigest()
    m={k:np.zeros_like(v) for k,v in P.items()};v={k:np.zeros_like(v) for k,v in P.items()}
    train_rng=np.random.default_rng(args.seed+1000);action_rng=np.random.default_rng(args.seed+2000)
    perturb_rng=np.random.default_rng(args.seed+3000)
    n=args.eval_n
    banks={'same':bank(90001,n,2,1,2),'longer':bank(90002,n,2,2,3),'long':bank(90003,n,2,4,6),
           'deeper':bank(90004,n,3,1,2),'imbalanced':bank(90005,n,2,2,6,True)}
    hist=[];tot={};last={};fork_hash=None;phase_counts={}
    for i in range(1,args.updates+1):
        boards=[make_board(train_rng) for _ in range(args.batch)]
        effective='fixed' if i<=args.prefix or (args.switch_back is not None and i>args.switch_back) else args.mode
        g,c=weighted_training_batch(P,boards,args.groups,action_rng,perturb_rng,effective)
        c['updates']=1;c['nonzero_grad']=int(any(np.any(x) for x in g.values()))
        norm=update(P,m,v,g,i,args.lr)
        phase='prefix' if i<=args.prefix else ('specialization' if args.switch_back is not None and i>args.switch_back else 'intervention')
        pc=phase_counts.setdefault(phase,{})
        for k,val in c.items():tot[k]=tot.get(k,0)+val;pc[k]=pc.get(k,0)+val
        if i==args.prefix:
            payload=b''.join(a.tobytes() for z in (P,m,v) for a in z.values())+json.dumps([r.bit_generator.state for r in (train_rng,action_rng,perturb_rng)],sort_keys=True).encode()
            fork_hash=hashlib.sha256(payload).hexdigest()
        if i%args.report_every==0 or i==args.updates or i==args.prefix or i==args.switch_back:
            e={name:evaluate(P,bs[:min(len(bs),64)],6) for name,bs in banks.items() if name in ('same','longer')}
            hist.append({'update':i,'train':{k:val-last.get(k,0) for k,val in tot.items()}, 'native_eval':e,'grad_norm':norm})
            last=tot.copy()
    assert tot['active_ticks']==6*args.updates*args.batch*args.groups*2
    assert tot['padded_ticks']==10*args.updates*args.batch*args.groups*2
    evals={name:{str(ticks):evaluate(P,bs,ticks) for ticks in (3,6,9,12,18)} for name,bs in banks.items()}
    result={'config':vars(args),'init_hash':init_hash,'training_counts':tot,'phase_counts':phase_counts,'fork_hash':fork_hash,'history':hist,'eval':evals,
            'diagnostic':diagnostics(P,banks['long'][:min(n,32)]),'weights':{k:x.tolist() for k,x in P.items()},
            'elapsed_seconds':time.time()-t0,'platform':platform.platform(),'numpy':np.__version__}
    path=Path(args.out);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2));print(json.dumps({'seed':args.seed,'mode':args.mode,'elapsed':result['elapsed_seconds'],'native':{k:v['6']['exact_mean_success'] for k,v in evals.items()}}),flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,default='fixed');p.add_argument('--seed',type=int,default=42)
    p.add_argument('--updates',type=int,default=1500);p.add_argument('--batch',type=int,default=24);p.add_argument('--groups',type=int,default=4)
    p.add_argument('--channels',type=int,default=12);p.add_argument('--lr',type=float,default=.003);p.add_argument('--eval-n',type=int,default=256)
    p.add_argument('--report-every',type=int,default=100);p.add_argument('--prefix',type=int,default=0);p.add_argument('--switch-back',type=int);p.add_argument('--out',required=True);args=p.parse_args()
    assert args.batch*args.groups%2==0 and args.groups>=2 and 0<=args.prefix<args.updates
    assert args.switch_back is None or args.prefix<args.switch_back<args.updates
    run(args)
if __name__=='__main__':main()
