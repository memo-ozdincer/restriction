"""Paired noise localization; original environment and optimizer unchanged."""
import argparse,hashlib,json,math,time,platform
from pathlib import Path
import numpy as np
import base
MODES=('fixed','all','early','final','final-dose','clipped','pre','low','high','shared','matched')

def variant(P,nb,mask,x,pos,candidates,ticks,cap,rng,mode,groups,cache=True):
    if mode=='fixed':
        return base.forward(P,nb,mask,x,pos,candidates,ticks,cap,rng,cache=cache)
    if mode in ('all','matched','low','high'):
        sigma={'low':.03,'high':.3}.get(mode,.1)
        return base.forward(P,nb,mask,x,pos,candidates,ticks,cap,rng,'hidden_noise',cache=cache,sigma=sigma)
    B,N,_=x.shape;C=len(P['out']);rows=np.arange(B)
    x=x.copy();x[rows,pos,2]=1
    valid=x[:,:,0,None]; h=np.zeros((B,N,C),'f')
    bx=x@P['obs']+P['bias'];records=[];noisy=0
    sigma=.1*math.sqrt(6) if mode=='final-dose' else .1
    for t in range(1,cap+1):
        prev=h;near=base.gather(prev,nb,mask); raw=prev@P['self']+near@P['near']+bx
        if mode=='shared':
            noise=np.repeat(rng.normal(0,sigma,(B//groups,N,C)).astype('f'),groups,axis=0)*valid
        else:
            noise=rng.normal(0,sigma,raw.shape).astype('f')*valid
        use=(mode not in ('early','final','final-dose') or (t<6 if mode=='early' else t==6))
        a=(ticks>=t)[:,None,None]; mult=None
        if mode=='pre' and use:raw=raw+noise
        z=np.tanh(raw)*valid
        val=z
        if use:
            noisy+=int(np.sum(a*valid))*C
            if mode!='pre':val=z+noise
            if mode=='clipped':
                mult=((val>-1)&(val<1)).astype('f')
                val=np.clip(val,-1,1)
        h=np.where(a,val,prev)
        if cache:records.append((prev,near,z,a,mult))
    ch=h[rows[:,None],candidates];logits=ch@P['out'];logits-=logits.max(axis=1,keepdims=True)
    pr=np.exp(logits);pr/=pr.sum(axis=1,keepdims=True)
    return pr,h,(records,x,valid,ch,candidates,nb,mask),0,noisy

def batch(P,boards,groups,action_rng,perturb_rng,mode):
    B0=len(boards);bs=[b for b in boards for _ in range(groups)];B=len(bs);rows=np.arange(B)
    nb,mask,x=base.pack(bs);pos=np.array([b.root for b in bs]);traces=[[] for _ in bs]
    decisions=[];active=padded=noisy=0;delta2=0.;outside=0;validcount=0
    for _ in range(boards[0].depth):
        cand=np.array([[p[0] for p in b.options[int(j)]] for b,j in zip(bs,pos)])
        ticks=np.full(B,6,np.int64)
        clean,_,clean_ca,_,_=base.forward(P,nb,mask,x,pos,cand,ticks,10,perturb_rng,cache=True)
        pr,h,ca,_,n=variant(P,nb,mask,x,pos,cand,ticks,10,perturb_rng,mode,groups)
        # Softmax margin of actual noisy forward is used exactly; derivative
        # through the margin follows clean computation in matched arm alone.
        actual_margin=(ca[3][:,0]-ca[3][:,1])@P['out']
        clean_margin=(clean_ca[3][:,0]-clean_ca[3][:,1])@P['out']
        delta2+=float(np.sum((actual_margin-clean_margin)**2))
        outside+=int(np.sum((np.abs(h)>1)&(x[:,:,0,None]>0)))
        validcount+=int(np.sum(x[:,:,0]))*len(P['out'])
        if mode=='matched':ca=clean_ca
        act=(action_rng.random(B)>=pr[:,0]).astype(int);decisions.append((pr,act,ca))
        active+=int(ticks.sum());padded+=10*B;noisy+=n
        for i,(b,j,a) in enumerate(zip(bs,pos,act)):
            path=b.options[int(j)][int(a)];traces[i].extend(path);pos[i]=path[-1]
    rewards=np.array([int(j==b.target) for b,j in zip(bs,pos)],dtype='f')
    verified=np.array([base.explicit_replay(b,tr) for b,tr in zip(bs,traces)])
    assert np.array_equal(rewards.astype(bool),verified)
    r=rewards.reshape(B0,groups);adv=(r-r.mean(axis=1,keepdims=True)).reshape(-1)
    g={k:np.zeros_like(v) for k,v in P.items()}
    for pr,act,ca in decisions:
        dl=pr.copy();dl[rows,act]-=1;dl*=adv[:,None]/B
        for k,v in base.backward(P,ca,dl).items():g[k]+=v
    return g,dict(wins=int(rewards.sum()),attempts=B,mixed=int(np.sum((r.sum(1)>0)&(r.sum(1)<groups))),
        active_forward=2*active,padded_forward=2*padded,active_backward=active,padded_backward=padded,
        noisy=noisy,primitive_moves=sum(map(len,traces)),margin_delta2=delta2,margin_samples=B*boards[0].depth,
        outside=outside,validcount=validcount)

def run(a):
    start=time.time();P=base.init_params(np.random.default_rng(a.seed),a.channels)
    m={k:np.zeros_like(v) for k,v in P.items()};v={k:np.zeros_like(v) for k,v in P.items()}
    train_rng=np.random.default_rng(a.seed+1000);action_rng=np.random.default_rng(a.seed+2000);perturb_rng=np.random.default_rng(a.seed+3000)
    n=a.eval_n;banks={'same':base.bank(90001,n,2,1,2),'longer':base.bank(90002,n,2,2,3),'long':base.bank(90003,n,2,4,6),'deeper':base.bank(90004,n,3,1,2),'giant':base.bank(91201,n,2,7,9)}
    fork=None;tot={};hist=[];phases={};checkpoint=None
    for i in range(1,a.updates+1):
        boards=[base.make_board(train_rng) for _ in range(a.batch)]
        mode='fixed' if i<=a.prefix else a.mode
        g,c=batch(P,boards,a.groups,action_rng,perturb_rng,mode)
        c['nonzero_gradient']=int(any(np.any(z) for z in g.values()))
        norm=base.update(P,m,v,g,i,a.lr)
        phase=phases.setdefault('prefix' if i<=a.prefix else 'intervention',{})
        for k,val in c.items():tot[k]=tot.get(k,0)+val;phase[k]=phase.get(k,0)+val
        if i==a.prefix:
            checkpoint=dict(weights={k:z.tolist() for k,z in P.items()},moments={k:z.tolist() for k,z in m.items()},variances={k:z.tolist() for k,z in v.items()},rng=[r.bit_generator.state for r in (train_rng,action_rng,perturb_rng)],update=i)
            fork=hashlib.sha256(b''.join(z.tobytes() for d in (P,m,v) for z in d.values())+json.dumps(checkpoint['rng'],sort_keys=True).encode()).hexdigest()
        if i==a.prefix or i==a.updates or i%100==0:
            hist.append(dict(update=i,counts=tot.copy(),norm=norm,longer6=base.evaluate(P,banks['longer'][:min(64,n)],6),longer18=base.evaluate(P,banks['longer'][:min(64,n)],18)))
    expected=2*a.updates*a.batch*a.groups
    assert tot['active_forward']==12*expected and tot['padded_forward']==20*expected
    assert tot['active_backward']==6*expected and tot['padded_backward']==10*expected
    ev={k:{str(t):base.evaluate(P,b,t) for t in (3,6,9,12,18,24,32,48)} for k,b in banks.items()}
    out=dict(config=vars(a),fork_hash=fork,checkpoint=checkpoint,counts=tot,phases=phases,history=hist,eval=ev,weights={k:z.tolist() for k,z in P.items()},final_optimizer=dict(m={k:z.tolist() for k,z in m.items()},v={k:z.tolist() for k,z in v.items()},rng=[r.bit_generator.state for r in (train_rng,action_rng,perturb_rng)],update=a.updates),elapsed=time.time()-start,numpy=np.__version__,platform=platform.platform())
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2))
    print(a.mode,a.seed,round(out['elapsed'],1),{k:round(ev['longer'][k]['exact_mean_success'],3) for k in ('6','18','48')},flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--seed',type=int,default=42)
    p.add_argument('--updates',type=int,default=600);p.add_argument('--prefix',type=int,default=100)
    p.add_argument('--batch',type=int,default=24);p.add_argument('--groups',type=int,default=4);p.add_argument('--channels',type=int,default=12);p.add_argument('--lr',type=float,default=.003);p.add_argument('--eval-n',type=int,default=256);p.add_argument('--out',required=True)
    a=p.parse_args();assert 0<a.prefix<a.updates;run(a)
