#!/usr/bin/env python3
"""Matched direct long-corridor training + exact optimizer fragility probe."""
from pathlib import Path
import argparse,copy,hashlib,json,time
import numpy as np
import corridor as c

MODES=('short-fixed','short-noise','long-budget','full-budget','long-attempts')
KEYS=('wins','attempts','mixed','active_ticks','padded_ticks','erased','noisy','primitive_moves',
      'forward_node_ticks','backward_node_ticks','active_node_ticks','updates','nonzero','zero_moved')

def digest(P,m,v,rng):
    return hashlib.sha256(b''.join(a.tobytes() for z in (P,m,v) for a in z.values())+
                          json.dumps([r.bit_generator.state for r in rng],sort_keys=True).encode()).hexdigest()

def l2(A,B):
    return float(np.sqrt(sum(np.sum((A[k]-B[k])**2,dtype=np.float64) for k in A)))
def norm(A):
    return float(np.sqrt(sum(np.sum(v*v,dtype=np.float64) for v in A.values())))

def cost(boards,groups,ticks,cap):
    return len(boards)*groups*max(len(b.adj) for b in boards)*cap*boards[0].depth

def batch(P,boards,groups,action,perturb,mode,ticks,cap):
    # Original batch code, generalized only to fixed tick count and actual padded cost.
    B0=len(boards);bs=[b for b in boards for _ in range(groups)];B=len(bs);rows=np.arange(B)
    nb,mask,x=c.pack(bs);pos=np.array([b.root for b in bs]);traces=[[] for _ in bs]
    decisions=[];active=padded=noisy=erased=0
    for _ in range(boards[0].depth):
        candidates=np.array([[p[0] for p in b.options[int(j)]] for b,j in zip(bs,pos)])
        pr,_,ca,e,n=c.forward(P,nb,mask,x,pos,candidates,np.full(B,ticks),cap,perturb,mode)
        act=(action.random(B)>=pr[:,0]).astype(int)
        decisions.append((pr,act,ca))
        active+=ticks*B;padded+=cap*B;noisy+=n;erased+=e
        for i,(b,j,a) in enumerate(zip(bs,pos,act)):
            path=b.options[int(j)][int(a)];traces[i].extend(path);pos[i]=path[-1]
    rewards=np.array([int(j==b.target) for b,j in zip(bs,pos)],dtype='f')
    verified=np.array([c.explicit_replay(b,tr) for b,tr in zip(bs,traces)])
    assert np.array_equal(rewards.astype(bool),verified)
    r=rewards.reshape(B0,groups);adv=(r-r.mean(axis=1,keepdims=True)).reshape(-1)
    g={k:np.zeros_like(v) for k,v in P.items()}
    for pr,act,ca in decisions:
        dl=pr.copy();dl[rows,act]-=1;dl*=adv[:,None]/B
        part=c.backward(P,ca,dl)
        for k in g:g[k]+=part[k]
    work=cost(boards,groups,ticks,cap)
    return g,dict(wins=int(rewards.sum()),attempts=B,mixed=int(np.sum((r.sum(axis=1)>0)&(r.sum(axis=1)<groups))),
                  active_ticks=active,padded_ticks=padded,erased=erased,noisy=noisy,primitive_moves=sum(map(len,traces)),
                  forward_node_ticks=work,backward_node_ticks=work,active_node_ticks=ticks*sum(len(b.adj) for b in bs)*boards[0].depth)

def empty(): return {k:0 for k in KEYS}
def train_step(P,m,v,rng,boards,groups,ticks,cap,mode,index,counts):
    g,co=batch(P,boards,groups,rng[1],rng[2],mode,ticks,cap)
    nz=any(np.any(z) for z in g.values());before=copy.deepcopy(P)
    c.update(P,m,v,g,index,.003)
    co.update(updates=1,nonzero=int(nz),zero_moved=int(not nz and l2(P,before)>0))
    for k in counts:counts[k]+=co[k]

def banks(n):
    return {'short':c.bank(18101,n,2,1,2),'medium':c.bank(18102,n,2,2,3),
            'long':c.bank(18103,n,2,4,6),'giant':c.bank(18104,n,2,7,9),
            'deeper':c.bank(18105,n,3,3,4)}

def evaluate(P,bs,full=False):
    if full:return {name:{str(t):c.evaluate(P,b,t) for t in (6,18,32,64)} for name,b in bs.items()}
    return {name:{str(t):c.evaluate(P,bs[name],t)} for name,t in [('short',6),('long',18),('giant',32)]}

def fragility(P,m,v,step,bs,seed,branch,updates,groups,batchsize):
    q,mm,vv=copy.deepcopy((P,m,v))
    rng=[np.random.default_rng(np.random.SeedSequence([seed,20261130,77,r])) for r in range(3)]
    if branch=='reset':
        mm={k:np.zeros_like(z) for k,z in q.items()};vv=copy.deepcopy(mm)
    counts=empty();records=[dict(update=0,eval=evaluate(q,bs),drift=0.,moment_norm=norm(mm),**counts)]
    for i in range(1,updates+1):
        if branch=='coast':
            zz={k:np.zeros_like(z) for k,z in q.items()};before=copy.deepcopy(q)
            c.update(q,mm,vv,zz,step+i,.003);counts['updates']+=1;counts['zero_moved']+=int(l2(q,before)>0)
        else:
            boards=[c.make_board(rng[0]) for _ in range(batchsize)]
            train_step(q,mm,vv,rng,boards,groups,6,10,'fixed',i if branch=='reset' else step+i,counts)
        if i in {1,5,20,updates}:
            records.append(dict(update=i,eval=evaluate(q,bs),drift=l2(P,q),moment_norm=norm(mm),**counts))
    return {'mode':branch,'records':records,'weights':{k:v.tolist() for k,v in q.items()}}

def robustness(P,bs,seed,directions):
    rng=np.random.default_rng(np.random.SeedSequence([seed,9876]))
    out=[]
    for j in range(directions):
        eps={k:rng.standard_normal(z.shape).astype('f') for k,z in P.items()}
        n=norm(eps)
        for magnitude in (.02,.05):
            for sign in (-1,1):
                q={k:z+sign*magnitude*eps[k]/n for k,z in P.items()}
                out.append(dict(direction=j,magnitude=magnitude,sign=sign,actual_l2=l2(P,q),
                                short=c.evaluate(q,bs['short'][:32],6),
                                long=c.evaluate(q,bs['long'][:32],18)))
    return out

def run(a):
    start=time.monotonic();seed=a.seed;P=c.init_params(np.random.default_rng(seed),12)
    m={k:np.zeros_like(z) for k,z in P.items()};v=copy.deepcopy(m)
    rng=[np.random.default_rng(seed+i) for i in (1000,2000,3000)]
    pc=empty()
    for step in range(1,a.prefix+1):
        bb=[c.make_board(rng[0]) for _ in range(a.batch)]
        train_step(P,m,v,rng,bb,a.groups,6,10,'fixed',step,pc)
    fork=digest(P,m,v,rng);cap_rng=copy.deepcopy(rng[0]);cap_budget=0
    for _ in range(a.updates):
        boards=[c.make_board(cap_rng) for _ in range(a.batch)]
        cap_budget+=2*cost(boards,a.groups,6,10)
    bs=banks(a.eval_n);before=evaluate(P,bs)
    step=a.prefix;counts=empty()
    spec={'short-fixed':(1,2,6,10,'fixed'),'short-noise':(1,2,6,10,'hidden_noise'),
          'long-budget':(4,6,18,18,'fixed'),'full-budget':(1,6,18,18,'fixed'),
          'long-attempts':(4,6,18,18,'fixed')}
    low,high,ticks,cap,mode=spec[a.mode];q0=copy.deepcopy(P)
    while step<a.prefix+a.updates:
        bb=[c.make_board(rng[0],low=low,high=high) for _ in range(a.batch)]
        work=2*cost(bb,a.groups,ticks,cap)
        if a.mode.endswith('budget') and counts['forward_node_ticks']+counts['backward_node_ticks']+work>cap_budget:break
        step+=1
        train_step(P,m,v,rng,bb,a.groups,ticks,cap,mode,step,counts)
    if a.mode.startswith('short'):
        assert counts['forward_node_ticks']+counts['backward_node_ticks']==cap_budget
    assert counts['forward_node_ticks']==counts['backward_node_ticks']
    assert counts['attempts']==counts['updates']*a.batch*a.groups
    ep=evaluate(P,bs,True);qualified=ep['long']['18']['exact_mean_success']>=.8 and ep['short']['6']['exact_mean_success']>=.9
    d=dict(parameter_norm=norm(P),parameter_drift=l2(P,q0),block_norm={k:float(np.linalg.norm(z)) for k,z in P.items()},
           block_drift={k:float(np.linalg.norm(P[k]-q0[k])) for k in P},moment_norm=norm(m),
           self_spectral_radius=float(max(abs(np.linalg.eigvals(P['self'])))),
           chain_spectral_radius=float(max(abs(np.linalg.eigvals(P['self']+2*P['near'])))),
           goal=c.diagnostics(P,bs['long'][:32]))
    # Archive every endpoint, including unqualified; no threshold changes training.
    branches={b:fragility(P,m,v,step,bs,seed,b,a.retain,a.groups,a.batch) for b in ('retain','reset','coast')}
    result=dict(config=vars(a),seed=seed,mode=a.mode,common_fork=fork,prefix_counts=pc,reference_budget=cap_budget,
                before=before,counts=counts,qualified=qualified,step=step,endpoint_eval=ep,mechanism=d,
                endpoint_weights={k:z.tolist() for k,z in P.items()},endpoint_m={k:z.tolist() for k,z in m.items()},
                endpoint_v={k:z.tolist() for k,z in v.items()},endpoint_rng=[r.bit_generator.state for r in rng],
                endpoint_hash=digest(P,m,v,rng),fragility=branches,
                robustness_reference={'short':c.evaluate(P,bs['short'][:32],6),'long':c.evaluate(P,bs['long'][:32],18)},
                robustness=robustness(P,bs,seed,a.directions),
                elapsed=time.monotonic()-start)
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2)+'\n')
    print(a.mode,seed,'updates',counts['updates'],'ratio',round((counts['forward_node_ticks']+counts['backward_node_ticks'])/cap_budget,3),
          'long',round(ep['long']['18']['exact_mean_success'],3),'giant',round(ep['giant']['32']['exact_mean_success'],3),
          'retain100',round(branches['retain']['records'][-1]['eval']['long']['18']['exact_mean_success'],3),'seconds',round(result['elapsed'],1),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--seed',type=int,required=True)
    p.add_argument('--prefix',type=int,default=100);p.add_argument('--updates',type=int,default=500)
    p.add_argument('--retain',type=int,default=100);p.add_argument('--batch',type=int,default=24)
    p.add_argument('--groups',type=int,default=4);p.add_argument('--eval-n',type=int,default=128)
    p.add_argument('--directions',type=int,default=4);p.add_argument('--out',required=True)
    run(p.parse_args())
