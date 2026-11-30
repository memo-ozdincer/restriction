#!/usr/bin/env python3
"""Dense exact paired corridor acquisition/retention optimizer panel."""
import argparse,hashlib,json,math,time
from pathlib import Path
import numpy as np
import base,localization
ROOT=Path(__file__).resolve().parent
OPTIMIZERS=('adam','current','skipzero')
MODES=('fixed','all')
def convert(d):return {k:np.array(z,'f') for k,z in d.items()}
def digest_arrays(*ds):return hashlib.sha256(b''.join(z.tobytes() for d in ds for z in d.values())).hexdigest()
def rng_json(rng):return json.dumps([r.bit_generator.state for r in rng],sort_keys=True)
def flat(d):return np.concatenate([v.reshape(-1) for v in d.values()])
def unflat(vec,shapes):
    d={};i=0
    for k,s in shapes.items():
        n=int(np.prod(s));d[k]=vec[i:i+n].reshape(s).copy();i+=n
    assert i==len(vec);return d
def load(seed):
    row=json.loads((ROOT/'anchors.json').read_text())[seed-42];assert row['seed']==seed
    cp=row['checkpoint'];P,m,v=map(convert,[cp['weights'],cp['moments'],cp['variances']])
    rr=[np.random.default_rng() for _ in cp['rng']]
    for r,st in zip(rr,cp['rng']):r.bit_generator.state=st
    fork=hashlib.sha256(b''.join(z.tobytes() for d in (P,m,v) for z in d.values())+rng_json(rr).encode()).hexdigest()
    assert fork==row['fixed']['fork_hash']==row['all']['fork_hash'] and cp['update']==100
    return P,m,v,rr,row
def update(P,m,v,g,clock,envstep,optimizer,lr=.003):
    nonzero=any(np.any(z) for z in g.values())
    norm=math.sqrt(sum(float(np.sum(z*z)) for z in g.values()))
    if optimizer=='skipzero' and not nonzero:return clock,norm,False
    clock+=1
    if optimizer in ('adam','skipzero'):
        norm=base.update(P,m,v,g,clock,lr)
    elif optimizer=='current':
        assert clock==envstep
        scale=min(1.,1/max(norm,1e-12))
        for k in P:
            grad=g[k]*scale;m[k]=grad.copy();v[k]=.999*v[k]+.001*grad*grad
            P[k]-=lr*m[k]/(np.sqrt(v[k]/(1-.999**clock))+1e-8)
    else:raise ValueError(optimizer)
    return clock,norm,True
def eval_banks(n,offset):
    return {'native6':(base.bank(98101+offset,n,2,1,2),6),
            'long18':(base.bank(98102+offset,n,2,4,6),18),
            'long32':(base.bank(98103+offset,n,2,4,6),32)}
def evaluate(P,banks):return {k:base.evaluate(P,b,t) for k,(b,t) in banks.items()}
def episodes(curve):
    state=False;entries=[];losses=[];runs=[];start=None
    for s,p in curve:
        if not state and p>=.90:
            entries.append(s);start=s;state=True
        elif state and p<.80:
            losses.append(s);runs.append({'entry':start,'loss':s,'duration':s-start});state=False
    if state:runs.append({'entry':start,'loss':None,'duration':curve[-1][0]-start+1})
    return {'entries':entries,'losses':losses,'excursions':runs}
def run(a):
    t0=time.monotonic();P,m,v,rr,row=load(a.seed);trng,arng,nrng=rr
    # Current-only discards momentum at fork; this changes optimizer state only.
    if a.optimizer=='current':m={k:np.zeros_like(z) for k,z in m.items()}
    clock=100;P0=flat(P).copy();shapes={k:list(v.shape) for k,v in P.items()}
    initial=digest_arrays(P,m,v)
    counts={'nonzero_gradient':0,'zero_gradient':0,'optimizer_calls':0,'zero_gradient_motion':0,'zero_gradient_still':0,'nonzero_gradient_motion':0,'nonzero_gradient_still':0}
    dense=[];hist=[];states=[];mom=[];var=[];clocks=[];allrng=[];arc=0.;task=hashlib.sha256()
    long=base.bank(98777,a.dense_n,2,4,6);monitor=eval_banks(a.monitor_n,0);confirm=eval_banks(a.confirm_n,1000)
    def capture(s):
        d=base.evaluate(P,long,32)
        dense.append([s,d['exact_mean_success']]);states.append(flat(P));mom.append(flat(m));var.append(flat(v));clocks.append(clock)
        allrng.append(json.loads(rng_json(rr)))
        if s%5==0 or s==a.updates:
            hist.append({'step':s,'evaluation':evaluate(P,monitor),'counts':dict(counts),'drift':float(np.linalg.norm(flat(P)-P0)),'path_length':arc})
    capture(100)
    for i in range(101,a.updates+1):
        boards=[base.make_board(trng) for _ in range(24)]
        for b in boards:task.update(repr(b).encode())
        g,c=localization.batch(P,boards,4,arng,nrng,a.mode)
        nonzero=any(np.any(z) for z in g.values());before=flat(P)
        clock,gn,applied=update(P,m,v,g,clock,i,a.optimizer)
        after=flat(P);moved=not np.array_equal(after,before);arc+=float(np.linalg.norm(after-before))
        counts['nonzero_gradient' if nonzero else 'zero_gradient']+=1
        counts[('nonzero' if nonzero else 'zero')+'_gradient_'+('motion' if moved else 'still')]+=1
        counts['optimizer_calls']+=int(applied)
        for k,z in c.items():counts[k]=counts.get(k,0)+z
        capture(i)
    e=episodes(dense);first=[]
    for name in ('entries','losses'):
        if e[name]:
            s=e[name][0];first.extend(t for t in (s-1,s,s+1) if 100<=t<=a.updates)
    fresh_steps=sorted(set(range(100,a.updates+1,100))|set(first)|{a.updates})
    fresh=[]
    for s in fresh_steps:fresh.append({'step':s,'evaluation':evaluate(unflat(states[s-100],shapes),confirm)})
    path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True)
    npz=path.with_suffix('.npz')
    np.savez_compressed(npz,weights=np.asarray(states,dtype='f'),m=np.asarray(mom,dtype='f'),v=np.asarray(var,dtype='f'),clock=np.array(clocks,dtype=np.int64))
    ref=row[a.mode];diff=float(np.max(np.abs(flat(P)-flat(convert(ref['final_weights']))))) if a.optimizer=='adam' and a.updates==600 else None
    out=dict(config=vars(a),fork_hash=ref['fork_hash'],source_sha256=ref['sha256'],initial_hash=initial,
             tensor_shapes=shapes,trajectory_sha256=hashlib.sha256(npz.read_bytes()).hexdigest(),rng_trajectory=allrng,
             task_hash=task.hexdigest(),dense=dense,episodes=e,history=hist,fresh=fresh,counts=counts,
             final_hash=digest_arrays(P,m,v),historical_max_weight_diff=diff,elapsed_s=time.monotonic()-t0)
    path.write_text(json.dumps(out,indent=2)+'\n')
    print(a.mode,a.optimizer,a.seed,'entry/loss',e['entries'],e['losses'],'peak',max(p for s,p in dense),'final',dense[-1][1],round(out['elapsed_s'],1),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--optimizer',choices=OPTIMIZERS,required=True);p.add_argument('--seed',choices=range(42,46),type=int,required=True);p.add_argument('--out',required=True);p.add_argument('--updates',type=int,default=600);p.add_argument('--dense-n',type=int,default=32);p.add_argument('--monitor-n',type=int,default=64);p.add_argument('--confirm-n',type=int,default=128)
    a=p.parse_args();assert a.updates>100;run(a)
