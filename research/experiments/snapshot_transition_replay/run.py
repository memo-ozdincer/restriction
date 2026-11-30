#!/usr/bin/env python3
"""Live, same-weight hidden state archive for native corridor decisions."""
import argparse
import hashlib
import json
import platform
import time
from pathlib import Path

import numpy as np
import corridor as base

MODES=("fixed","independent","same","permute","root-only","late-only","all-shared", "unrelated", "scrambled", "same-switch")


def phase_mode(mode, update, prefix, switch):
    if update <= prefix:
        return "prefix"
    return ("fixed" if update > switch else "same") if mode=="same-switch" else mode


def hash_state(P,m,v,rngs):
    payload=b"".join(a.tobytes() for z in (P,m,v) for a in z.values())
    payload+=json.dumps([r.bit_generator.state for r in rngs],sort_keys=True).encode()
    return hashlib.sha256(payload).hexdigest()


def backward_state(P,cache,dlogit,extra_dh=None):
    """Same analytic gradient as corridor, also return adjoint wrt starting hidden state."""
    records,x,valid,ch,candidates,nb,mask=cache
    B,N,_=x.shape; C=len(P['out']); rows=np.arange(B)
    g={k:np.zeros_like(v) for k,v in P.items()}
    g['out']=(ch*dlogit[:,:,None]).sum(axis=(0,1))
    dh=np.zeros((B,N,C),'f')
    dh[rows[:,None],candidates]+=dlogit[:,:,None]*P['out']
    if extra_dh is not None:
        dh+=extra_dh
    for prev,near,z,active,mult in reversed(records):
        dz=dh*active
        if mult is not None:
            dz=dz*mult
        raw=dz*(1-z*z)*valid
        flat=raw.reshape(-1,C)
        g['self']+=prev.reshape(-1,C).T@flat
        g['near']+=near.reshape(-1,C).T@flat
        g['obs']+=x.reshape(-1,3).T@flat
        g['bias']+=flat.sum(axis=0)
        dh=dh*(~active)+raw@P['self'].T+base.gather(raw@P['near'].T,nb,mask)
    return g,dh


def prefix_bank(P,boards,groups,perturb_rng,noisy,sigma):
    """All junction observations generated before sampling any external action."""
    bs=[]; ps=[]; meta=[]; index={}
    for j,b in enumerate(boards):
        for slot,pos in enumerate(b.options):
            index[j,pos]=len(bs)
            for k in range(groups):
                bs.append(b); ps.append(pos); meta.append((j,slot,k))
    nb,mask,x=base.pack(bs)
    pos=np.asarray(ps)
    candidates=np.array([[p[0] for p in b.options[j]] for b,j in zip(bs,pos)])
    _,states,cache,erased,noisy_count=base.forward(P,nb,mask,x,pos,candidates,
         np.full(len(bs),3),3,perturb_rng,"hidden_noise" if noisy else "fixed",sigma=sigma)
    assert erased==0
    return dict(states=states,cache=cache,index=index,meta=meta,nprefix=len(bs),
                noisy=noisy_count)


def select_donors(bank,boards,positions,groups,mode,select_rng,decision=0):
    B=len(positions)
    js=np.repeat(np.arange(len(boards)),groups)
    ks=np.tile(np.arange(groups),len(boards))
    slot_lookup=[{p:i for i,p in enumerate(b.options)} for b in boards]
    slots=np.asarray([slot_lookup[j][p] for j,p in zip(js,positions)])
    sampled=select_rng.integers(groups,size=B)
    shift=int(select_rng.integers(1,len(boards)))
    if mode=="unrelated":
        donors=(js+shift)%len(boards)
        donor_pos=[list(boards[j].options)[s] for j,s in zip(donors,slots)]
    else:
        donors=js
        donor_pos=positions
    if mode in ("fixed","independent") or (mode=="root-only" and decision!=0) or (mode=="late-only" and decision==0):
        sampled=ks
    elif mode=="permute":
        sampled=np.concatenate([select_rng.permutation(groups) for _ in boards])
    elif mode=="all-shared":
        # One index per board; different reached junctions correctly refer to separate donor banks.
        sampled=np.repeat(sampled[::groups],groups)
    ids=np.asarray([bank["index"][j,p]+k for j,p,k in zip(donors,donor_pos,sampled)])
    for i,idx in enumerate(ids):
        assert bank["meta"][idx] == (int(donors[i]),int(slots[i]),int(sampled[i]))
        assert (donors[i]==js[i]) == (mode!="unrelated")
    return ids


def archive_batch(P,boards,groups,action_rng,perturb_rng,select_rng,scramble_rng,mode,sigma=.1):
    noisy=mode!="fixed"
    bank=prefix_bank(P,boards,groups,perturb_rng,noisy,sigma)
    bs=[b for b in boards for _ in range(groups)]
    B0=len(boards);B=len(bs);rows=np.arange(B)
    nb,mask,x=base.pack(bs);valid=x[:,:,0,None]
    pos=np.asarray([b.root for b in bs])
    traces=[[] for _ in bs]
    records=[]; counts=np.zeros(bank["nprefix"],np.int64)
    noisy_count=bank["noisy"]
    norm_sum=0.; snapshots_used=0
    all_snapshots_matched=0
    stage_reuse={}
    for decision in range(boards[0].depth):
        ids=select_donors(bank,boards,pos,groups,mode,select_rng,decision)
        stage_reuse[f"decision{decision}_reuse"] = int(len(ids)-len(set(ids)))
        signs=np.ones_like(bank["states"][ids])
        # Draw paired sign streams in every arm, use only in scrambled.
        random_signs=(2*scramble_rng.integers(2,size=signs.shape)-1).astype('f')
        if mode=="scrambled":signs=random_signs
        h0=bank["states"][ids]*signs*valid
        if mode=="scrambled":
            assert np.allclose((h0*h0).sum((1,2)),(bank["states"][ids]**2).sum((1,2)))
        norm_sum+=float(np.sqrt((h0*h0).sum((1,2))).sum())
        snapshots_used+=len(ids)
        all_snapshots_matched+=int(mode!="unrelated")*len(ids)
        counts+=np.bincount(ids,minlength=bank["nprefix"])
        candidates=np.array([[p[0] for p in b.options[int(j)]] for b,j in zip(bs,pos)])
        pr,_,ca,erased,n=base.forward(P,nb,mask,x,pos,candidates,np.full(B,3),3,
              perturb_rng,"hidden_noise" if noisy else "fixed",h0=h0,sigma=sigma)
        assert erased==0
        noisy_count+=n
        act=(action_rng.random(B)>=pr[:,0]).astype(int)
        records.append((pr,act,ca,ids,signs,pos.copy()))
        for i,(b,j,a) in enumerate(zip(bs,pos,act)):
            path=b.options[int(j)][a]
            traces[i].extend(path)
            pos[i]=path[-1]
    rewards=np.array([int(j==b.target) for b,j in zip(bs,pos)],dtype='f')
    assert np.array_equal(rewards.astype(bool),[base.explicit_replay(b,tr) for b,tr in zip(bs,traces)])
    rr=rewards.reshape(B0,groups);adv=(rr-rr.mean(axis=1,keepdims=True)).reshape(-1)
    g={k:np.zeros_like(v) for k,v in P.items()}
    donor_grad=np.zeros_like(bank["states"])
    for decision,(pr,act,ca,ids,signs,positions) in enumerate(records):
        # Read-only estimator diagnostics. Compare ordered within-board pairs
        # reaching the same observation, conditional on a shared prefix donor.
        board_ids=ids.reshape(B0,groups); pp=positions.reshape(B0,groups)
        aa=act.reshape(B0,groups); ss=(pr[:,0]-1.+act).reshape(B0,groups)
        pairs=(pp[:,:,None]==pp[:,None,:]) & ~np.eye(groups,dtype=bool)[None,:,:]
        share=(board_ids[:,:,None]==board_ids[:,None,:])
        for tag,pair_mask in (("shared",pairs&share),("distinct",pairs&~share)):
            pref=f"decision{decision}_{tag}"
            stage_reuse[pref+"_pairs"]=int(pair_mask.sum())
            stage_reuse[pref+"_action_agree"]=int(((aa[:,:,None]==aa[:,None,:])&pair_mask).sum())
            stage_reuse[pref+"_score_inner"]=float((ss[:,:,None]*ss[:,None,:]*pair_mask).sum())
            stage_reuse[pref+"_reward_inner"]=float((rr[:,:,None]*rr[:,None,:]*pair_mask).sum())
            stage_reuse[pref+"_reward_marginal"]=float((rr[:,:,None]*pair_mask).sum())
        dl=pr.copy();dl[rows,act]-=1;dl*=adv[:,None]/B
        part,dh0=backward_state(P,ca,dl)
        np.add.at(donor_grad,ids,dh0*signs*valid)
        for k in g:g[k]+=part[k]
    stage_reuse["suffix_gradient_sq_sum"]=float(sum(np.sum(x*x) for x in g.values()))
    part,_=backward_state(P,bank["cache"],np.zeros((bank["nprefix"],2),'f'),donor_grad)
    stage_reuse["prefix_gradient_sq_sum"]=float(sum(np.sum(x*x) for x in part.values()))
    stage_reuse["prefix_suffix_gradient_inner"]=float(sum(np.sum(g[k]*part[k]) for k in g))
    for k in g:g[k]+=part[k]
    prefix_ticks=3*bank["nprefix"];suffix_ticks=3*B*boards[0].depth
    return g,dict(wins=int(rewards.sum()),attempts=B,mixed=int(((rr.sum(1)>0)&(rr.sum(1)<groups)).sum()),
            donor_prefix_ticks=prefix_ticks,suffix_ticks=suffix_ticks,active_ticks=prefix_ticks+suffix_ticks,
            padded_ticks=prefix_ticks+suffix_ticks,noisy=noisy_count,erased=0,
            primitive_moves=sum(map(len,traces)),snapshot_uses=snapshots_used,
            unique_donors=int((counts>0).sum()),reused_uses=int((counts-1).clip(0).sum()),
            same_observation_uses=all_snapshots_matched,snapshot_norm_sum=norm_sum,
            generated_donors=bank["nprefix"],**stage_reuse)


def run(args):
    t0=time.time()
    P=base.init_params(np.random.default_rng(args.seed),args.channels)
    init_hash=hashlib.sha256(b"".join(a.tobytes() for a in P.values())).hexdigest()
    m={k:np.zeros_like(v) for k,v in P.items()};v={k:np.zeros_like(v) for k,v in P.items()}
    train_rng=np.random.default_rng(args.seed+1000)
    action_rng=np.random.default_rng(args.seed+2000)
    perturb_rng=np.random.default_rng(args.seed+3000)
    select_rng=np.random.default_rng(args.seed+4000+args.select_offset*1000003);scramble_rng=np.random.default_rng(args.seed+5000)
    rngs=[train_rng,action_rng,perturb_rng,select_rng,scramble_rng]
    n=args.eval_n
    banks={name:base.bank(seed,n,depth,lo,hi) for name,seed,depth,lo,hi in
           [('same',90001,2,1,2),('longer',90002,2,2,3),('long',90003,2,4,6),('deeper',90004,3,1,2)]}
    training_counts={};phase_counts={};history=[];fork=None;pre_switch=None;captures=[];prefix_learning_hash=None
    board_digest=hashlib.sha256()
    for i in range(1,args.updates+1):
        boards=[base.make_board(train_rng) for _ in range(args.batch)]
        board_digest.update(repr(boards).encode())
        effective=phase_mode(args.mode,i,args.prefix,args.switch)
        if effective=="prefix":
            g,c=base.weighted_training_batch(P,boards,args.groups,action_rng,perturb_rng,"fixed")
        else:
            g,c=archive_batch(P,boards,args.groups,action_rng,perturb_rng,select_rng,scramble_rng,effective,args.sigma)
        c["updates"]=1;c["nonzero_grad"]=int(any(np.any(a) for a in g.values()))
        c["gradient_sq_sum"]=float(sum(np.sum(x*x) for x in g.values()))
        norm=base.update(P,m,v,g,i,args.lr)
        phase="prefix" if effective=="prefix" else ("specialization" if args.mode=="same-switch" and i>args.switch else "intervention")
        pc=phase_counts.setdefault(phase,{})
        for k,val in c.items():
            training_counts[k]=training_counts.get(k,0)+val
            pc[k]=pc.get(k,0)+val
        if i==args.prefix:
            fork=hash_state(P,m,v,rngs)
            prefix_learning_hash=hash_state(P,m,v,rngs[:3])
        if i==args.switch:
            pre_switch=hash_state(P,m,v,rngs)
        if i%args.report_every==0 or i in (args.updates,args.prefix,args.switch):
            panel={name:base.evaluate(P,bs[:min(64,n)],6) for name,bs in banks.items()
                   if name in ("same","longer","deeper")}
            history.append(dict(update=i,mode=effective,total_wins=training_counts["wins"],
                                total_attempts=training_counts["attempts"],grad_norm=norm,native_eval=panel))
        if i>=args.prefix and (i%args.capture_every==0 or i in (args.updates,args.prefix)):
            diag={name:base.evaluate(P,banks[name][:min(64,n)],t) for name,t in (("long",18),("longer",18),("same",6))}
            captures.append(dict(update=i,eval=diag,state_hash=hash_state(P,m,v,rngs),parameter_hash=hashlib.sha256(b"".join(a.tobytes() for a in P.values())).hexdigest(),weights={k:a.tolist() for k,a in P.items()},
                optimizer_m={k:a.tolist() for k,a in m.items()}, optimizer_v={k:a.tolist() for k,a in v.items()},
                rng_states=[r.bit_generator.state for r in rngs],gradient_norm=norm,nonzero_grad=c["nonzero_grad"],
                wins=c["wins"],mixed=c["mixed"]))
    evals={name:{str(t):base.evaluate(P,bs,t) for t in (3,6,9,12,18)} for name,bs in banks.items()}
    fresh={family:base.evaluate(P,base.bank(seed,args.fresh_n,d,lo,hi),tick) for family,seed,d,lo,hi,tick in (
       ("long18",29112,2,4,6,18),("longer32",29113,2,7,9,32),("deep18",29114,3,3,4,18),("depth4_12",29115,4,1,2,12))}
    result=dict(config=vars(args),init_hash=init_hash,fork_hash=fork,prefix_learning_hash=prefix_learning_hash,pre_switch_hash=pre_switch,
                train_board_sha256=board_digest.hexdigest(),training_counts=training_counts,
                phase_counts=phase_counts,history=history,eval=evals,fresh=fresh,captures=captures,weights={k:a.tolist() for k,a in P.items()},
                diagnostic=base.diagnostics(P,banks["long"][:min(n,32)]),elapsed=time.time()-t0,
                platform=platform.platform(),numpy=np.__version__)
    path=Path(args.out);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(dict(mode=args.mode,seed=args.seed,seconds=result["elapsed"],
           native={name:panel["6"]["exact_mean_success"] for name,panel in evals.items()})),flush=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--mode",choices=MODES,required=True);p.add_argument("--seed",type=int,required=True)
    p.add_argument("--updates",type=int,default=600);p.add_argument("--prefix",type=int,default=100)
    p.add_argument("--switch",type=int,default=400);p.add_argument("--report-every",type=int,default=100)
    p.add_argument("--batch",type=int,default=24);p.add_argument("--groups",type=int,default=4)
    p.add_argument("--channels",type=int,default=12);p.add_argument("--lr",type=float,default=.003)
    p.add_argument("--sigma",type=float,default=.1);p.add_argument("--eval-n",type=int,default=256)
    p.add_argument("--select-offset",type=int,default=0);p.add_argument("--capture-every",type=int,default=25)
    p.add_argument("--fresh-n",type=int,default=512)
    p.add_argument("--out",required=True)
    args=p.parse_args()
    assert args.batch>=2 and args.groups>=2 and args.batch*args.groups%2==0
    assert 0<args.prefix<args.switch<args.updates
    run(args)

if __name__=="__main__":
    main()
