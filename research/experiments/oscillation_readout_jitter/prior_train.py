#!/usr/bin/env python3
"""Terminal-only counterfactual internal-reasoning continuation on exact branch puzzles."""
from __future__ import annotations
import argparse,hashlib,json,time,platform
from pathlib import Path
import numpy as np
import base
MODES=('reset','noise6','ordinary12','replan','replan_noise','replan_interrupt')


def alt_obs(x,boards,rng):
    alt=x.copy();changed=0
    for i,b in enumerate(boards):
        if rng.random()<.5:
            other=int(rng.choice([t for t in b.leaves if t!=b.target]));alt[i,b.target,1]=0;alt[i,other,1]=1;changed+=1
    return alt,changed


def backseg(P,cache,dlogit=None,dh=None):
    """Base manual BPTT, with gradient returned to segment start; no auxiliary loss."""
    records,x,valid,ch,candidates,nb,mask=cache;B,N,_=x.shape;C=len(P['out']);rows=np.arange(B)
    g={k:np.zeros_like(v) for k,v in P.items()}
    if dh is None:dh=np.zeros((B,N,C),'f')
    else:dh=dh.copy()
    if dlogit is not None:
        g['out']=(ch*dlogit[:,:,None]).sum(axis=(0,1))
        dh[rows[:,None],candidates]+=dlogit[:,:,None]*P['out']
    for prev,near,z,active,mult in reversed(records):
        dz=dh*active
        if mult is not None:dz=dz*mult
        raw=dz*(1-z*z)*valid;flat=raw.reshape(-1,C)
        g['self']+=prev.reshape(-1,C).T@flat;g['near']+=near.reshape(-1,C).T@flat
        g['obs']+=x.reshape(-1,3).T@flat;g['bias']+=flat.sum(axis=0)
        dh=dh*(~active)+raw@P['self'].T+base.gather(raw@P['near'].T,nb,mask)
    return g,dh


def two_segment(P,nb,mask,x,alt,pos,ca,rng,mode):
    B=len(pos);ticks=np.full(B,6)
    first=x if mode=='ordinary12' else alt
    _,h1,c1,_,_=base.forward(P,nb,mask,first,pos,ca,ticks,6,rng)
    keep=mode not in ('reset','noise6');km=None;erased=0
    if mode=='replan_interrupt':
        km=(rng.random(h1.shape)>=.2).astype('f');erased=int(np.sum((1-km)*x[:,:,0,None]));h1=h1*km
    phase2='hidden_noise' if mode in ('noise6','replan_noise') else 'fixed'
    pr,_,c2,_,noisy=base.forward(P,nb,mask,x,pos,ca,ticks,6,rng,phase2,h0=h1 if keep else None)
    return pr,(c1,c2,keep,km),noisy,erased


def grad_two(P,cache,dl):
    c1,c2,keep,km=cache;g,dh=backseg(P,c2,dlogit=dl)
    if not keep:dh=np.zeros_like(dh)
    if km is not None:dh=dh*km
    g1,_=backseg(P,c1,dh=dh)
    for k in g:g[k]+=g1[k]
    return g


def batch(P,boards,groups,action_rng,perturb_rng,altrng,mode):
    bs=[b for b in boards for _ in range(groups)];B=len(bs);rows=np.arange(B)
    nb,mask,x=base.pack(bs);pos=np.array([b.root for b in bs]);traces=[[] for _ in bs];records=[]
    changed=noisy=erased=0
    for _ in range(boards[0].depth):
        ca=np.array([[p[0] for p in b.options[int(j)]] for b,j in zip(bs,pos)])
        alt,n=alt_obs(x,bs,altrng);changed+=n
        pr,cache,no,er=two_segment(P,nb,mask,x,alt,pos,ca,perturb_rng,mode);noisy+=no;erased+=er
        act=(action_rng.random(B)>=pr[:,0]).astype(int);records.append((pr,act,cache))
        for i,(b,j,a) in enumerate(zip(bs,pos,act)):
            p=b.options[int(j)][int(a)];traces[i].extend(p);pos[i]=p[-1]
    r=np.array([j==b.target for b,j in zip(bs,pos)],dtype='f');assert np.array_equal(r.astype(bool),[base.explicit_replay(b,tr) for b,tr in zip(bs,traces)])
    rg=r.reshape(len(boards),groups);adv=(rg-rg.mean(axis=1,keepdims=True)).reshape(-1)
    g={k:np.zeros_like(v) for k,v in P.items()}
    for pr,act,cache in records:
        dl=pr.copy();dl[rows,act]-=1;dl*=adv[:,None]/B;part=grad_two(P,cache,dl)
        for k in g:g[k]+=part[k]
    return g,{'wins':int(r.sum()),'attempts':B,'active_ticks':B*len(records)*12,'backward_ticks':B*len(records)*12,
              'changed_observations_proposed':changed,'actual_changed_prethought':0 if mode=='ordinary12' else changed,
              'noisy':noisy,'erased':erased,'primitive_moves':sum(map(len,traces)),
              'mixed':int(np.sum((rg.sum(axis=1)>0)&(rg.sum(axis=1)<groups)))}


def revision(P,boards,oldticks,newticks,changed=True,seed=723,chunk=32):
    """Exogenous goal switch during root deliberation; no external move until final goal restored.
    Exact terminal success includes subsequent native no-carry decisions; sampled paths verified.
    """
    rng=np.random.default_rng(seed);correct_probs=[];final_probs=[];wins=0;count=0
    prior_correct=[]
    for k in range(0,len(boards),chunk):
        bs=boards[k:k+chunk];B=len(bs);rows=np.arange(B);nb,mask,x=base.pack(bs)
        pos=np.array([b.root for b in bs]);ca=np.array([[p[0] for p in b.options[b.root]] for b in bs]);true=np.array([base.true_next(b,b.root) for b in bs]);old=x.copy()
        if changed:
            for i,b in enumerate(bs):
                candidates=[leaf for leaf in b.leaves if base.true_next(base.Board(b.adj,b.root,leaf,b.options,b.leaves,b.depth),b.root)!=true[i]]
                j=int(rng.choice(candidates));old[i,b.target,1]=0;old[i,j,1]=1
        if oldticks:
            prior,h1,_,_,_=base.forward(P,nb,mask,old,pos,ca,np.full(B,oldticks),oldticks,rng,cache=False)
            prior_correct.extend(prior[rows,1-true if changed else true].tolist())
        else:h1=None
        pr,_,_,_,_=base.forward(P,nb,mask,x,pos,ca,np.full(B,newticks),newticks,rng,h0=h1,cache=False)
        prob=pr[rows,true].astype('d');correct_probs.extend(prob.tolist())
        # Independent external trajectory and exact successful-path expectation.
        exactpos=np.array([b.options[b.root][a][-1] for b,a in zip(bs,true)])
        acts=(rng.random(B)>=pr[:,0]).astype(int);samplepos=np.empty(B,dtype=int);traces=[]
        for i,b in enumerate(bs):
            path=b.options[b.root][acts[i]];traces.append(path.copy());samplepos[i]=path[-1]
        for _ in range(1,bs[0].depth):
            ca=np.array([[p[0] for p in b.options[int(j)]] for b,j in zip(bs,exactpos)])
            tru=np.array([base.true_next(b,int(j)) for b,j in zip(bs,exactpos)])
            px,_,_,_,_=base.forward(P,nb,mask,x,exactpos,ca,np.full(B,newticks),newticks,rng,cache=False)
            prob*=px[rows,tru];exactpos=np.array([b.options[int(j)][a][-1] for b,j,a in zip(bs,exactpos,tru)])
            sc=np.array([[p[0] for p in b.options[int(j)]] for b,j in zip(bs,samplepos)])
            sp,_,_,_,_=base.forward(P,nb,mask,x,samplepos,sc,np.full(B,newticks),newticks,rng,cache=False)
            acts=(rng.random(B)>=sp[:,0]).astype(int)
            for i,(b,j,a) in enumerate(zip(bs,samplepos,acts)):
                path=b.options[int(j)][a];traces[i].extend(path);samplepos[i]=path[-1]
        assert all(j==b.target for b,j in zip(bs,exactpos))
        checked=[base.explicit_replay(b,tr) for b,tr in zip(bs,traces)];assert checked==[j==b.target for b,j in zip(bs,samplepos)]
        wins+=sum(checked);count+=B;final_probs.extend(prob.tolist())
    return {'first_correct':float(np.mean(correct_probs)),'initial_old_correct':float(np.mean(prior_correct)) if prior_correct else None,
            'exact_success':float(np.mean(final_probs)),'wins':wins,'total':count}


def banks(n,stress=False):
    off=100000 if stress else 0
    return {'same':base.bank(90001+off,n,2,1,2),'longer':base.bank(90002+off,n,2,2,3),'long':base.bank(90003+off,n,2,4,6),
            'deeper':base.bank(90004+off,n,3,1,2)}


def measure(P,bank):
    ordinary={k:{str(t):base.evaluate(P,b,t) for t in (6,12,18)} for k,b in bank.items()}
    re={k:{f'{old}-{new}-{kind}':revision(P,b,old,new,kind=='changed')
           for old in (6,12) for new in (6,12,18) for kind in ('changed','same')} for k,b in bank.items() if k in ('long','longer')}
    return {'ordinary':ordinary,'revision':re}


def load_weights(path):
    raw=Path(path).read_bytes();x=json.loads(raw)
    assert x['config']['mode']=='hidden_noise' and x['config']['updates']==600 and x['config']['switch_back'] is None
    return {k:np.array(v,'f') for k,v in x['weights'].items()},x['config']['seed'],hashlib.sha256(raw).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--checkpoint',required=True)
    p.add_argument('--out',required=True);p.add_argument('--updates',type=int,default=300);p.add_argument('--batch',type=int,default=24);p.add_argument('--groups',type=int,default=4)
    p.add_argument('--eval-n',type=int,default=256);p.add_argument('--lr',type=float,default=.003);a=p.parse_args();t0=time.time()
    P,seed,source_sha=load_weights(a.checkpoint);init_hash=hashlib.sha256(b''.join(v.tobytes() for v in P.values())).hexdigest()
    m={k:np.zeros_like(v) for k,v in P.items()};v={k:np.zeros_like(v) for k,v in P.items()}
    train_rng=np.random.default_rng(seed+41000);act=np.random.default_rng(seed+42000);noise=np.random.default_rng(seed+43000);alt=np.random.default_rng(seed+44000)
    mainbank=banks(a.eval_n);stress=banks(a.eval_n,True);before=measure(P,mainbank);counts={};hist=[]
    for i in range(1,a.updates+1):
        br=[base.make_board(train_rng) for _ in range(a.batch)];g,c=batch(P,br,a.groups,act,noise,alt,a.mode)
        c['nonzero_grad']=int(any(np.any(w) for w in g.values()));norm=base.update(P,m,v,g,i,a.lr)
        for k,z in c.items():counts[k]=counts.get(k,0)+z
        if i%100==0 or i==a.updates:
            subset=mainbank['long'][:min(a.eval_n,32)];hist.append({'update':i,'grad_norm':norm,'wins':counts['wins'],
            'fresh18':base.evaluate(P,subset,18),'stale6_18':revision(P,subset,6,18)})
    expected=a.updates*a.batch*a.groups*2*12;assert counts['active_ticks']==counts['backward_ticks']==expected
    output={'config':vars(a),'seed':seed,'source_sha256':source_sha,'init_hash':init_hash,'counts':counts,'history':hist,
            'before':before,'after':measure(P,mainbank),'stress':measure(P,stress),'weights':{k:x.tolist() for k,x in P.items()},
            'elapsed_seconds':time.time()-t0,'numpy':np.__version__,'platform':platform.platform()}
    path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(output,indent=2))
    print(json.dumps({'seed':seed,'mode':a.mode,'sec':output['elapsed_seconds'],'fresh18':output['after']['ordinary']['long']['18']['exact_mean_success'],
          'stale6_18':output['after']['revision']['long']['6-18-changed']['exact_success']}),flush=True)
if __name__=='__main__':main()
