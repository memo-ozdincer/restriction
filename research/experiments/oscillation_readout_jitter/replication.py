#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, platform, time
from pathlib import Path
import numpy as np
import base, prior_train as prior

MODES=('ordinary12','replan','replan_interrupt','same_interrupt','reset','jitter_replan','jitter_interrupt')
TICKS=120

def segment(P, nb, mask, x, alt, pos, ca, rng, mode, oldticks):
    b=len(pos)
    first=x if mode in ('ordinary12','same_interrupt') else alt
    _,h,c1,_,_=base.forward(P,nb,mask,first,pos,ca,np.full(b,oldticks),oldticks,rng)
    km=None; erased=0
    if mode.endswith('interrupt'):
        km=(rng.random(h.shape)>=.2).astype('f')
        erased=int(np.sum((1-km)*x[:,:,0,None]));h=h*km
    pr,_,c2,_,_=base.forward(P,nb,mask,x,pos,ca,np.full(b,12-oldticks),12-oldticks,rng,h0=None if mode=='reset' else h)
    return pr,(c1,c2,mode!='reset',km),erased

def batch(P,boards,groups,action_rng,perturb_rng,altrng,schedule_rng,mode):
    bs=[b for b in boards for _ in range(groups)]; B=len(bs); rows=np.arange(B)
    nb,mask,x=base.pack(bs);pos=np.array([b.root for b in bs]);traces=[[] for _ in bs]
    records=[];changed=erased=0; boundary_hist=np.zeros(13,dtype=int)
    for _ in range(boards[0].depth):
        ca=np.array([[p[0] for p in b.options[int(j)]] for b,j in zip(bs,pos)])
        alt,n=prior.alt_obs(x,bs,altrng);changed+=n
        oldticks=int(schedule_rng.integers(3,10)) if mode.startswith('jitter_') else 6
        boundary_hist[oldticks]+=B
        pr,cache,er=segment(P,nb,mask,x,alt,pos,ca,perturb_rng,mode,oldticks);erased+=er
        act=(action_rng.random(B)>=pr[:,0]).astype(int);records.append((pr,act,cache))
        for i,(b,j,a) in enumerate(zip(bs,pos,act)):
            path=b.options[int(j)][int(a)];traces[i].extend(path);pos[i]=path[-1]
    r=np.array([j==b.target for b,j in zip(bs,pos)],dtype='f')
    assert np.array_equal(r.astype(bool),[base.explicit_replay(b,tr) for b,tr in zip(bs,traces)])
    rg=r.reshape(len(boards),groups);adv=(rg-rg.mean(axis=1,keepdims=True)).reshape(-1)
    g={k:np.zeros_like(v) for k,v in P.items()}
    for pr,act,cache in records:
        dl=pr.copy();dl[rows,act]-=1;dl*=adv[:,None]/B
        part=prior.grad_two(P,cache,dl)
        for k in g:g[k]+=part[k]
    return g,{'wins':int(r.sum()),'attempts':B,'active_ticks':B*len(records)*12,
              'backward_ticks':B*len(records)*12,
              'changed_observations_proposed':changed,'actual_changed_prethought':0 if mode in ('ordinary12','same_interrupt') else changed,
              'erased':erased,'primitive_moves':sum(map(len,traces)),
              'mixed':int(np.sum((rg.sum(1)>0)&(rg.sum(1)<groups)))},boundary_hist

def root_traces(P,boards,max_ticks=TICKS):
    """One constant-input recurrent trajectory with exact branch probabilities.
    Compare prethought under independently chosen opposite branch, continued true goal.
    """
    nb,mask,x=base.pack(boards);B=len(boards);rows=np.arange(B)
    pos=np.array([b.root for b in boards]);ca=np.array([[p[0] for p in b.options[b.root]] for b in boards])
    true=np.array([base.true_next(b,b.root) for b in boards])
    alt=x.copy();rng=np.random.default_rng(723)
    for i,b in enumerate(boards):
        new=[leaf for leaf in b.leaves if base.true_next(base.Board(b.adj,b.root,leaf,b.options,b.leaves,b.depth),b.root)!=true[i]]
        target=int(rng.choice(new));alt[i,b.target,1]=0;alt[i,target,1]=1
    def trace(obs,h0=None):
        state=h0; vals=[]
        for t in range(max_ticks):
            p,state,*_=base.forward(P,nb,mask,obs,pos,ca,np.ones(B,dtype=int),1,rng,cache=False,h0=state)
            vals.append(p[rows,true].copy())
        return np.array(vals)
    fresh=trace(x)
    _,old,*_=base.forward(P,nb,mask,alt,pos,ca,np.full(B,6),6,rng,cache=False)
    stale=trace(x,old)
    return fresh,stale

def metrics(trace,first_tick=12,last_tick=48):
    ts=trace[first_tick-1:last_tick]
    low=ts.min(0);high=ts.max(0);sign=np.zeros(ts.shape[1],dtype='i')
    crossings=np.zeros_like(sign)
    for row in ts:
        new=np.where(row<.25,-1,np.where(row>.75,1,0))
        crossings+=(sign!=0)&(new!=0)&(sign!=new)
        sign=np.where(new!=0,new,sign)
    return {'mean_correct_by_tick':trace.mean(1,dtype='d').tolist(),
            'mean_range':float((high-low).mean()),'aggregate_range':float(np.ptp(ts.mean(1))),
            'strong_reversal_fraction':float(((low<.25)&(high>.75)).mean()),
            'repeated_reversal_fraction':float((crossings>=2).mean()),
            'mean_hysteresis_crossings':float(crossings.mean()),'mean_correct':float(ts.mean()),
            'crossing_histogram':np.bincount(crossings).tolist()}

def late_metrics(trace):
    ts=trace[60:120];sign=np.zeros(ts.shape[1],dtype='i');crossings=np.zeros_like(sign)
    for row in ts:
        new=np.where(row<=.2,-1,np.where(row>=.8,1,0))
        crossings+=(sign!=0)&(new!=0)&(sign!=new)
        sign=np.where(new!=0,new,sign)
    stable=ts[:,crossings>=3]
    lag=np.arange(1,31)
    if stable.shape[1]:
        errors=np.array([np.abs(stable[l:]-stable[:-l]).mean(0) for l in lag])
        best=errors.argmin(0)
        period=np.bincount(lag[best],minlength=31)
        mean_residual=float(errors[best,np.arange(len(best))].mean())
    else:period=np.zeros(31,int);mean_residual=None
    return {'persistent_fraction':float((crossings>=3).mean()),'mean_hysteresis_crossings':float(crossings.mean()),
            'crossing_histogram':np.bincount(crossings).tolist(),
            'late_readout_mean':float(ts.mean()),'best_lag_histogram':period.tolist(),
            'mean_best_lag_residual':mean_residual}


def measure(P,bank,full=False):
    actual={}
    for name,trace in zip(('fresh','stale6'),root_traces(P,bank['long'])):
        actual[name]=metrics(trace);actual[name]['late']=late_metrics(trace)
    if full:
        actual['episodes']={k:{str(t):base.evaluate(P,b,t) for t in (6,12,18)} for k,b in bank.items()}
    return actual

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--checkpoint',required=True)
    p.add_argument('--offset',type=int,default=0);p.add_argument('--updates',type=int,default=300)
    p.add_argument('--batch',type=int,default=24);p.add_argument('--groups',type=int,default=4)
    p.add_argument('--eval-n',type=int,default=256);p.add_argument('--lr',type=float,default=.003)
    p.add_argument('--out',required=True);a=p.parse_args();t0=time.time()
    P,seed,source_sha=prior.load_weights(a.checkpoint)
    init_hash=hashlib.sha256(b''.join(v.tobytes() for v in P.values())).hexdigest()
    m={k:np.zeros_like(v) for k,v in P.items()};v={k:np.zeros_like(v) for k,v in P.items()}
    s=seed+a.offset
    train_rng=np.random.default_rng(s+41000);act=np.random.default_rng(s+42000)
    noise=np.random.default_rng(s+43000);alt=np.random.default_rng(s+44000)
    sched=np.random.default_rng(s+45000)
    mainbank=prior.banks(a.eval_n);stress=prior.banks(a.eval_n,True)
    counts={};hist=[];boundhist=np.zeros(13,dtype=int)
    hist.append({'update':0,'metrics':measure(P,mainbank)})
    for i in range(1,a.updates+1):
        br=[base.make_board(train_rng) for _ in range(a.batch)]
        g,c,bh=batch(P,br,a.groups,act,noise,alt,sched,a.mode)
        c['nonzero_grad']=int(any(np.any(w) for w in g.values()));norm=base.update(P,m,v,g,i,a.lr)
        for k,z in c.items():counts[k]=counts.get(k,0)+z
        boundhist+=bh
        if i%100==0 or i==a.updates:
            hist.append({'update':i,'grad_norm':norm,'wins':counts['wins'],'metrics':measure(P,mainbank)})
    expected=a.updates*a.batch*a.groups*2*12
    assert counts['active_ticks']==counts['backward_ticks']==expected
    assert int(boundhist.sum())==counts['attempts']*2
    out={'config':vars(a),'seed':seed,'source_sha256':source_sha,'init_hash':init_hash,
         'counts':counts,'boundary_hist':boundhist.tolist(),'history':hist,
         'main':measure(P,mainbank,True),'stress':measure(P,stress,True),
         'weights':{k:w.tolist() for k,w in P.items()},'elapsed':time.time()-t0,'platform':platform.platform(),'numpy':np.__version__}
    path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(out,indent=2))
    print(a.mode,seed,a.offset,out['main']['fresh']['repeated_reversal_fraction'],out['stress']['fresh']['repeated_reversal_fraction'],flush=True)
if __name__=='__main__':main()
