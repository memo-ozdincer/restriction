"""Exact-terminal arithmetic consolidation, no intermediate labels or rewards."""
import argparse, hashlib, json, math, time, platform,sys
from pathlib import Path
import numpy as np
import base, prior, bigint

ROOT=Path(__file__).resolve().parent
MODES=('fixed','skip','current','anchor','stepmatch','mix6','mix32','frozen')
KEYS=('self','near','obs','bias','sum','sum_b','carry','carry_b')
def checksum(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def copy(w):return {k:v.copy() for k,v in w.items()}
def norm(w):return math.sqrt(sum(float(np.sum(x.astype('d')**2)) for x in w.values()))
def delta(w,v):return {k:w[k]-v[k] for k in w}
def rnghash(r):return hashlib.sha256(json.dumps([z.bit_generator.state for z in r],sort_keys=True).encode()).hexdigest()

def reconstruct(a):
    w,m,v,info=prior.load(a.base_checkpoint,a.base_meta)
    cfg=info['source_config']; r=prior.streams(info,a.stream); tr,ar,nr=r
    historical=json.loads(Path(a.historical).read_text())
    assert historical['config']['mode']=='noise30' and historical['config']['stream']==a.stream
    assert historical['config']['updates']==4000
    for t in range(2401,4001):
        width=int(tr.integers(1,6));x,y=base.tasks(tr,cfg['batch'],width,'random')
        g,_=base.batch(w,x,y,cfg['groups'],'noise30',ar,nr);base.update(w,m,v,g,t,cfg['lr'])
    diff=max(float(np.max(np.abs(w[k]-np.array(historical['weights'][k],'f')))) for k in w)
    assert rnghash(r)==historical['final_rng_hash']
    meta={'source_sha256':checksum(a.historical),'historical_max_diff':diff,'state_sha256':base.hash_state(w,m,v),
          'rng_hash':rnghash(r),'rngs':[z.bit_generator.state for z in r],'config':cfg,'step':4000,'stream':a.stream,'optimizer_origin':'exact-retained','start_clock':4000,'host':platform.platform(),'numpy':np.__version__,'python':sys.version}
    # Do not silently substitute a cross-hardware reconstructed policy.
    if diff!=0:
        if not a.fallback_reset:raise RuntimeError(f'historical reproduction drift {diff}; exact checkpoint required')
        w={k:np.array(z,'f') for k,z in historical['weights'].items()}
        m={k:np.zeros_like(z) for k,z in w.items()};v=copy(m)
        meta['optimizer_origin']='archived-weights-reset-Adam';meta['start_clock']=0;meta['state_sha256']=base.hash_state(w,m,v)
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(p,**{f'{s}_{k}':z for s,d in [('w',w),('m',m),('v',v)] for k,z in d.items()})
    meta['checkpoint_sha256']=checksum(p);Path(str(p)+'.json').write_text(json.dumps(meta,indent=2)+'\n')
    return meta

def load(p):
    meta=json.loads(Path(str(p)+'.json').read_text());assert checksum(p)==meta['checkpoint_sha256']
    with np.load(p) as z:
        w,m,v=[{k:z[f'{s}_{k}'].copy() for k in KEYS} for s in ('w','m','v')]
    assert base.hash_state(w,m,v)==meta['state_sha256']
    rng=[np.random.default_rng() for _ in range(3)]
    for a,b in zip(rng,meta['rngs']):a.bit_generator.state=b
    assert rnghash(rng)==meta['rng_hash']
    return w,m,v,rng,meta

def forward_all(w,x,max_ticks):
    h=np.zeros((len(x),x.shape[1],len(w['sum'])),'f')
    bx=x@w['obs']+w['bias'];history=[]
    for _ in range(max_ticks):
        prev=h;near=np.zeros_like(h);near[:,1:]=h[:,:-1]
        h=np.tanh(prev@w['self']+near@w['near']+bx)
        history.append((prev,near,h))
    return history

def readout(w,h):
    logits=np.concatenate([h[:,1:]@w['sum']+w['sum_b'][0],
                           (h[:,-1]@w['carry']+w['carry_b'][0])[:,None]],1)
    return base.sigmoid(logits)

def backward_multi(w,x,history,depth,dl):
    """Same padded recurrent reverse pass; gradient injected only at selected output ticks."""
    C=len(w['sum']);g={k:np.zeros_like(v) for k,v in w.items()};dh=np.zeros_like(history[-1][2])
    for t in range(len(history),0,-1):
        prev,near,z=history[t-1]
        sel=(depth==t)
        if sel.any():
            d=dl*sel[:,None]
            g['sum']+=z[:,1:].reshape(-1,C).T@d[:,:-1].reshape(-1);g['sum_b'][0]+=d[:,:-1].sum()
            g['carry']+=z[:,-1].T@d[:,-1];g['carry_b'][0]+=d[:,-1].sum()
            dh[:,1:]+=d[:,:-1,None]*w['sum'];dh[:,-1]+=d[:,-1,None]*w['carry']
        raw=dh*(1-z*z);flat=raw.reshape(-1,C)
        g['self']+=prev.reshape(-1,C).T@flat;g['near']+=near.reshape(-1,C).T@flat
        g['obs']+=x.reshape(-1,4).T@flat;g['bias']+=flat.sum(0)
        dh=raw@w['self'].T;dh[:,:-1]+=raw[:,1:]@w['near'].T
    return g

def batch(w,x,y,groups,mode,arng,max_ticks=32):
    B0=len(x);x=np.repeat(x,groups,axis=0);y=np.repeat(y,groups,axis=0)
    B,N,_=x.shape
    depths=np.full(B,4,dtype='i')
    if mode in ('mix6','mix32'):
        depths.reshape(B0,groups)[:,groups//2:]=6 if mode=='mix6' else 32
    history=forward_all(w,x,max_ticks);p=np.empty(y.shape,'f')
    for t in np.unique(depths):
        sel=depths==t;p[sel]=readout(w,history[t-1][2][sel])
    acts=(arng.random(p.shape)<p).astype('i')
    wins=np.all(acts==y,axis=1)
    assert wins.tolist()==[base.verify(a,b) for a,b in zip(x,acts)]
    r=wins.reshape(B0,2,groups//2).astype('f')
    adv=(r-r.mean(2,keepdims=True)).reshape(-1)
    dl=(p-acts.astype('f'))*adv[:,None]/B
    g=backward_multi(w,x,history,depths,dl)
    c={'attempts':B,'wins':int(wins.sum()),'mixed':int(((r.sum(2)>0)&(r.sum(2)<groups//2)).sum()),
       'forward_node_ticks':B*N*max_ticks,'backward_node_ticks':B*N*max_ticks,
       'active_node_ticks':int(depths.sum())*N}
    for d in (4,6,32):
        sel=depths==d;c[f'attempts{d}']=int(sel.sum());c[f'wins{d}']=int(wins[sel].sum())
    return g,c

def optimizer(w,m,v,g,clock,mode,anchor,radius,step_target=None):
    old=copy(w);nz=any(np.any(z) for z in g.values());gn=norm(g)
    if mode=='skip' and not nz:return clock,0.,nz,0.
    clock+=1
    if mode=='current':
        scale=min(1.,1/max(gn,1e-12))
        for k in w:
            grad=g[k]*scale;m[k]=grad
            v[k]=.999*v[k]+.001*grad*grad
            w[k]-=.003*grad/(np.sqrt(v[k]/(1-.999**clock))+1e-8)
    else:base.update(w,m,v,g,clock,.003)
    if mode=='anchor':
        d=delta(w,anchor);n=norm(d)
        if n>radius:
            for k in w:w[k][...]=anchor[k]+d[k]*(radius/n)
    if mode=='stepmatch':
        d=delta(w,old);n=norm(d)
        if n:
            for k in w:w[k][...]=old[k]+d[k]*(step_target/n)
    actual=norm(delta(w,old));unmatched=abs(actual-step_target) if mode=='stepmatch' else 0.
    return clock,actual,nz,unmatched

def evaluate(w,n,include_big=True):
    out={}
    for kind in ('random','balanced','propagate'):
        out[f'5-{kind}']=base.evaluate(w,5,kind,[4,6,32],n,120000+1000*('random','balanced','propagate').index(kind))
    for width in (8,16,32):
        out[f'{width}-random']=base.evaluate(w,width,'random',[2*width],n,120000+width)
    if include_big:
        banks=[bigint.make_bank(256,k,n//2,120256+1000*j) for j,k in enumerate(('random','balanced','propagate'))]
        x=np.concatenate([b[0] for b in banks],0);out['256']={}
        for t,p in bigint.unroll(w,x,(512,1024)):
            off=0;out['256'][str(t)]={}
            for k,(xx,y,ss,u,sha) in zip(('random','balanced','propagate'),banks):
                q=bigint.score(p[off:off+len(xx)],xx,y,ss,u);q['bank_sha256']=sha;out['256'][str(t)][k]=q;off+=len(xx)
    return out

def train(a):
    w,m,v,rng,meta=load(a.checkpoint);tr,ar,nr=rng;anchor=copy(w);radius=.01*norm(anchor);clock=meta.get('start_clock',4000)
    hist=[];counts={};steps=[];path=0.;taskhash=hashlib.sha256();moving=zero_moving=nonzero=unmatched=0
    before=evaluate(w,a.eval_n,True)
    targets=None
    if a.mode=='stepmatch':
        record=json.loads(Path(a.anchor_record).read_text());assert record['mode']=='anchor' and record['stream']==meta['stream']
        assert record['initial_hash']==meta['state_sha256'] and record['updates']==a.updates
        targets=record['step_l2']
    start=time.monotonic()
    if a.mode!='frozen':
        for i in range(1,a.updates+1):
            width=int(tr.integers(1,6));x,y=base.tasks(tr,meta['config']['batch'],width,'random')
            taskhash.update(x.tobytes()+y.tobytes())
            g,c=batch(w,x,y,meta['config']['groups'],a.mode,ar)
            clock,step,nz,err=optimizer(w,m,v,g,clock,a.mode,anchor,radius,
                                        targets[i-1] if targets is not None else None)
            steps.append(step);path+=step;moving+=int(step>0);zero_moving+=int(step>0 and not nz);nonzero+=int(nz);unmatched+=err
            for k,z in c.items():counts[k]=counts.get(k,0)+z
            if i in (1,5,20,100,200,400,800,a.updates):
                # Fixed, predetermined eval checkpoint; no training feedback.
                hist.append(dict(update=i,path=path,displacement=norm(delta(w,anchor)),count=dict(counts),
                    moving=moving,zero_moving=zero_moving,nonzero=nonzero,eval=evaluate(w,a.eval_n,include_big=i==a.updates)))
    after=hist[-1]['eval'] if hist else before
    rec=dict(mode=a.mode,stream=meta['stream'],initial_hash=meta['state_sha256'],
             initial_rng=meta['rng_hash'],source_checkpoint_sha256=meta['checkpoint_sha256'],historical_max_diff=meta['historical_max_diff'],
             updates=a.updates,eval_n=a.eval_n,optimizer_origin=meta.get('optimizer_origin','exact-retained'),clock=clock,counts=counts,steps_actual=moving,zero_gradient_moving=zero_moving,
             nonzero_gradients=nonzero,task_stream_hash=taskhash.hexdigest(),radius=radius,path=path,displacement=norm(delta(w,anchor)),
             unmatched_step_l2=unmatched,step_l2=steps,before=before,history=hist,eval=after,weights={k:z.tolist() for k,z in w.items()},seconds=time.monotonic()-start)
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(rec,indent=2)+'\n')
    print(a.mode,meta['stream'],'native4',after['5-random']['4']['exact'],'long256',after['256']['512']['random']['exact'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
    r=sub.add_parser('reconstruct');r.add_argument('--stream',type=int,required=True);r.add_argument('--base-checkpoint',required=True);r.add_argument('--base-meta',required=True);r.add_argument('--historical',required=True);r.add_argument('--out',required=True);r.add_argument('--fallback-reset',action='store_true')
    t=sub.add_parser('train');t.add_argument('--mode',choices=MODES,required=True);t.add_argument('--checkpoint',required=True);t.add_argument('--anchor-record');t.add_argument('--out',required=True);t.add_argument('--updates',type=int,default=800);t.add_argument('--eval-n',type=int,default=128)
    a=p.parse_args();reconstruct(a) if a.cmd=='reconstruct' else train(a)
