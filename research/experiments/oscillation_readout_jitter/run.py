#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,json,time,platform
from pathlib import Path
import numpy as np
import base,prior_train as prior, replication as rep

MODES=('var_same','var_replan','var_same_interrupt','var_replan_interrupt')
FIXED_MODES=('ordinary12','replan','same_interrupt','replan_interrupt')

def schedule(rng,n_groups,g):
    assert g%2==0
    mag=rng.choice(4,size=(n_groups,g//2),p=[1/7,2/7,2/7,2/7])
    ticks=np.concatenate([6-mag,6+mag],axis=1)
    order=np.argsort(rng.random(ticks.shape),axis=1)
    ticks=np.take_along_axis(ticks,order,axis=1)
    assert np.all(ticks.sum(1)==6*g)
    return ticks.reshape(-1)

def segment(P,nb,mask,x,alt,pos,ca,rng,mode,newticks):
    b=len(pos)
    first=alt if 'replan' in mode else x
    _,h,c1,_,_=base.forward(P,nb,mask,first,pos,ca,np.full(b,6),6,rng)
    km=None;erased=0
    if mode.endswith('interrupt'):
        km=(rng.random(h.shape)>=.2).astype('f')
        erased=int(np.sum((1-km)*x[:,:,0,None]));h=h*km
    pr,_,c2,_,_=base.forward(P,nb,mask,x,pos,ca,newticks,9,rng,h0=h)
    return pr,(c1,c2,True,km),erased

def batch(P,boards,groups,action_rng,perturb_rng,altrng,schedule_rng,mode,force_fixed=False):
    bs=[b for b in boards for _ in range(groups)];B=len(bs);rows=np.arange(B)
    nb,mask,x=base.pack(bs);pos=np.array([b.root for b in bs]);traces=[[] for _ in bs]
    records=[];changed=erased=active=0;hist=np.zeros(16,dtype=int)
    for _ in range(boards[0].depth):
        ca=np.array([[p[0] for p in b.options[int(j)]] for b,j in zip(bs,pos)])
        alt,n=prior.alt_obs(x,bs,altrng);changed+=n
        ticks=np.full(B,6) if force_fixed else schedule(schedule_rng,len(boards),groups)
        active+=int(np.sum(ticks+6))
        hist+=np.bincount(ticks+6,minlength=16)
        pr,cache,er=segment(P,nb,mask,x,alt,pos,ca,perturb_rng,mode,ticks);erased+=er
        act=(action_rng.random(B)>=pr[:,0]).astype(int);records.append((pr,act,cache))
        for i,(b,j,a) in enumerate(zip(bs,pos,act)):
            path=b.options[int(j)][int(a)];traces[i].extend(path);pos[i]=path[-1]
    r=np.array([j==b.target for b,j in zip(bs,pos)],dtype='f')
    assert np.array_equal(r.astype(bool),[base.explicit_replay(b,tr) for b,tr in zip(bs,traces)])
    rg=r.reshape(len(boards),groups);adv=(rg-rg.mean(1,keepdims=True)).reshape(-1)
    g={k:np.zeros_like(v) for k,v in P.items()}
    for pr,act,cache in records:
        dl=pr.copy();dl[rows,act]-=1;dl*=adv[:,None]/B
        part=prior.grad_two(P,cache,dl)
        for k in g:g[k]+=part[k]
    assert active==12*B*len(records)
    return g,{'wins':int(r.sum()),'attempts':B,'active_ticks':active,'backward_ticks':active,
              'padded_ticks':15*B*len(records),'padded_backward_ticks':15*B*len(records),
              'changed_observations_proposed':changed,'actual_changed_prethought':changed if 'replan' in mode else 0,
              'erased':erased,'primitive_moves':sum(map(len,traces)),
              'mixed':int(np.sum((rg.sum(1)>0)&(rg.sum(1)<groups)))},hist

def measure(P,bank,full=False):
    actual=rep.measure(P,bank,False)
    if full:
        actual['episodes']={k:{str(t):base.evaluate(P,b,t) for t in (6,9,10,11,12,13,14,15,18)} for k,b in bank.items()}
        actual['variable_readout_mean']={k:float(np.mean([v[str(t)]['exact_mean_success'] for t in range(9,16)])) for k,v in actual['episodes'].items()}
    return actual

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--mode',choices=MODES);p.add_argument('--checkpoint');p.add_argument('--fixed',type=Path)
    p.add_argument('--offset',type=int,default=1000);p.add_argument('--updates',type=int,default=300)
    p.add_argument('--batch',type=int,default=24);p.add_argument('--groups',type=int,default=4)
    p.add_argument('--eval-n',type=int,default=256);p.add_argument('--lr',type=float,default=.003)
    p.add_argument('--out',required=True);a=p.parse_args();t0=time.time()
    mainbank=prior.banks(a.eval_n);stress=prior.banks(a.eval_n,True)
    if a.fixed:
        raw=a.fixed.read_bytes();old=json.loads(raw);seed=old['seed']
        mode=old['config']['mode'];assert mode in FIXED_MODES and old['config']['offset']==1000
        P={k:np.array(v,'f') for k,v in old['weights'].items()}
        out={'config':vars(a)|{'mode':mode,'fixed':str(a.fixed)},'seed':seed,'source_sha256':old['source_sha256'],
             'init_hash':old['init_hash'],'counts':old['counts'],'fixed_result_sha256':hashlib.sha256(raw).hexdigest(),
             'main':measure(P,mainbank,True),'stress':measure(P,stress,True),'weights':old['weights']}
    else:
        assert a.mode and a.checkpoint
        P,seed,source_sha=prior.load_weights(a.checkpoint)
        init_hash=hashlib.sha256(b''.join(v.tobytes() for v in P.values())).hexdigest()
        m={k:np.zeros_like(v) for k,v in P.items()};v={k:np.zeros_like(v) for k,v in P.items()}
        s=seed+a.offset
        train_rng=np.random.default_rng(s+41000);act=np.random.default_rng(s+42000)
        noise=np.random.default_rng(s+43000);alt=np.random.default_rng(s+44000);sched=np.random.default_rng(s+45000)
        counts={};hist=[];boundary=np.zeros(16,dtype=int)
        hist.append({'update':0,'metrics':measure(P,mainbank)})
        for i in range(1,a.updates+1):
            boards=[base.make_board(train_rng) for _ in range(a.batch)]
            g,c,h=batch(P,boards,a.groups,act,noise,alt,sched,a.mode)
            c['nonzero_grad']=int(any(np.any(w) for w in g.values()));norm=base.update(P,m,v,g,i,a.lr)
            for k,z in c.items():counts[k]=counts.get(k,0)+z
            boundary+=h
            if i%100==0 or i==a.updates:
                hist.append({'update':i,'grad_norm':norm,'wins':counts['wins'],'metrics':measure(P,mainbank)})
        n=a.updates*a.batch*a.groups*2
        assert counts['active_ticks']==counts['backward_ticks']==n*12
        assert counts['padded_ticks']==counts['padded_backward_ticks']==n*15
        assert boundary.sum()==n and np.dot(boundary,np.arange(16))==n*12
        out={'config':vars(a),'seed':seed,'source_sha256':source_sha,'init_hash':init_hash,'counts':counts,'readout_hist':boundary.tolist(),
             'history':hist,'main':measure(P,mainbank,True),'stress':measure(P,stress,True),'weights':{k:w.tolist() for k,w in P.items()}}
    out.update({'elapsed':time.time()-t0,'platform':platform.platform(),'numpy':np.__version__})
    path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(out,indent=2))
    print(out['config']['mode'],seed,out['main']['fresh']['late']['persistent_fraction'],out['stress']['fresh']['late']['persistent_fraction'],flush=True)
if __name__=='__main__':main()
