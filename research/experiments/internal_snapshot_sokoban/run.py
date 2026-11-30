"""Native push-Sokoban, first-action live internal snapshot transfer."""
import argparse,hashlib,json,time,platform
from pathlib import Path
import numpy as np
import base
MODES=('fixed','independent','same','same-switch')
N,C,H=base.N,base.C,base.H

def forward(P,x,m,c,valid,ticks,rng,sigma,h0=None):
    B=len(x);h=np.zeros((B,N,C),'f') if h0 is None else h0
    v=x[:,:,0,None];bx=x@P['obs']+P['bias'];rec=[]
    for _ in range(ticks):
        prev=h;near=base.gather(prev,m);z=np.tanh(prev@P['self']+near@P['near']+bx)*v
        eps=rng.normal(0,1,z.shape).astype('f')
        h=(z+eps*np.float32(sigma))*v;rec.append((prev,near,z))
    ch=h[np.arange(B)[:,None,None],c]
    logits=(ch*P['out']).sum((2,3));logits=np.where(valid,logits,-1e9);logits-=logits.max(1,keepdims=True)
    p=np.exp(logits);p/=p.sum(1,keepdims=True)
    return p,h,(rec,x,m,c,ch,v)

def backward(P,ca,dl,initial_adjoint=None):
    rec,x,m,c,ch,v=ca;B=len(x);rows=np.arange(B)
    g={k:np.zeros_like(z) for k,z in P.items()};g['out']=(ch*dl[:,:,None,None]).sum((0,1))
    dh=np.zeros((B,N,C),'f')
    for j in range(8):
        for k in range(3):dh[rows,c[:,j,k]]+=dl[:,j,None]*P['out'][k]
    if initial_adjoint is not None:dh+=initial_adjoint
    for prev,near,z in rec[::-1]:
        raw=dh*(1-z*z)*v;flat=raw.reshape(-1,C)
        g['self']+=prev.reshape(-1,C).T@flat;g['near']+=near.reshape(-1,C).T@flat
        g['obs']+=x.reshape(-1,4).T@flat;g['bias']+=flat.sum(0)
        dh=raw@P['self'].T+base.gather(raw@P['near'].T,m)
    return g,dh

def phase(m,t,p,s):
    if t<=p:return 'fixed'
    if m=='same-switch':return 'same' if t<=s else 'fixed'
    return m

def rollout(P,boards,g,mode,rng,prng,srng,sigma=.1):
    bs=[b for b in boards for _ in range(g)];B=len(bs);states=[(b[2],b[3]) for b in bs];moves=[[] for _ in bs];hist=[]
    sig=0 if mode=='fixed' else sigma;reuse=0;distinct=0
    for step in range(H):
        x,m,c,v,aa=base.setup(bs,states)
        _,h,pc=forward(P,x,m,c,v,3,prng,sig)
        draw=np.repeat(np.arange(len(boards)),g)*g+srng.integers(g,size=B)
        ids=draw if mode=='same' and step==0 else np.arange(B)
        if step==0:
            assert np.array_equal(x,x[ids]) and np.array_equal(c,c[ids]) and np.array_equal(v,v[ids])
            distinct=len(np.unique(ids));reuse=B-distinct
        p,_,ca=forward(P,x,m,c,v,3,prng,sig,h[ids])
        a=np.minimum((rng.random(B)[:,None]>=p.cumsum(1)).sum(1),v.sum(1)-1)
        for i,j in enumerate(a):
            if aa[i]:
                assert j<len(aa[i]);act=aa[i][j];states[i]=base.push(states[i][0],act);moves[i].extend(act[3])
        hist.append((p,a,ca,pc,ids,h.shape))
    rewards=np.array([int(b==board[1]) for (b,_),board in zip(states,bs)],'f')
    for board,trace,state in zip(bs,moves,states):
        assert base.primitive_replay(board[0],board[2],board[3],trace)==state
    r=rewards.reshape(-1,g);adv=(r-r.mean(1,keepdims=True)).reshape(-1)
    grad={k:np.zeros_like(v) for k,v in P.items()}
    for p,a,ca,pc,ids,hshape in hist:
        dl=p.copy();dl[np.arange(B),a]-=1;dl*=adv[:,None]/B
        part,dh=backward(P,ca,dl);donor=np.zeros(hshape,'f');np.add.at(donor,ids,dh)
        pre,_=backward(P,pc,np.zeros_like(dl),donor)
        for k in grad:grad[k]+=part[k]+pre[k]
    return grad,dict(wins=int(rewards.sum()),attempts=B,ticks=B*H*6,node_ticks=B*H*6*N,
        first_donor_uses=B,first_donor_reused=reuse,first_distinct_donors=distinct,
        mixed=int(((r.sum(1)>0)&(r.sum(1)<g)).sum()),
        primitive_moves=sum(map(len,moves)),nonzero_grad=int(any(np.any(v) for v in grad.values())))

def hs(P,m,v,rngs):
    h=hashlib.sha256(b''.join(a.tobytes() for z in (P,m,v) for a in z.values()))
    h.update(json.dumps([r.bit_generator.state for r in rngs],sort_keys=True).encode())
    return h.hexdigest()

def main(a):
    t0=time.time();P=base.init(a.seed);m={k:np.zeros_like(v) for k,v in P.items()};v={k:np.zeros_like(v) for k,v in P.items()}
    task,act,noise,select=[np.random.default_rng(a.seed+100*j) for j in range(1,5)]
    rngs=[task,act,noise,select];initial=hs(P,m,v,rngs)
    trainbank,evaluations=base.banks(a.eval);hist=[];counts={};fork=None;switch=None;digest=hashlib.sha256()
    for t in range(1,a.updates+1):
        ids=task.integers(len(trainbank),size=a.batch);digest.update(ids.tobytes());batch=[trainbank[int(i)] for i in ids]
        k=phase(a.mode,t,a.prefix,a.switch)
        g,c=rollout(P,batch,a.groups,k,act,noise,select,a.sigma);base.adam(P,m,v,g,t)
        for name,z in c.items():counts[name]=counts.get(name,0)+z
        if t==a.prefix:fork=hs(P,m,v,rngs)
        if t==a.switch:switch=hs(P,m,v,rngs)
        if t%100==0 or t in (a.updates,a.prefix,a.switch):
            evals={}
            for name,banks in evaluations.items():
                rr=base.rollout(P,banks[:min(16,len(banks))],4,6,'fixed',np.random.default_rng(901),np.random.default_rng(902),False)
                evals[name]=[int(rr.sum()),len(rr)]
            hist.append(dict(update=t,counts=counts.copy(),eval6=evals))
    results={}
    for name,banks in evaluations.items():
        results[name]={}
        for ticks in (6,12,18,32):
            rr=base.rollout(P,banks,4,ticks,'fixed',np.random.default_rng(901),np.random.default_rng(902),False)
            results[name][str(ticks)]=[int(rr.sum()),len(rr)]
    out={'config':vars(a),'weights':{k:w.tolist() for k,w in P.items()},'adam_m':{k:w.tolist() for k,w in m.items()},
         'adam_v':{k:w.tolist() for k,w in v.items()},'rng_states':[r.bit_generator.state for r in rngs],
         'history':hist,'initial_hash':initial,'fork_hash':fork,'switch_hash':switch,
         'training_counts':counts,'batch_sequence_hash':digest.hexdigest(),
         'train_sha256':hashlib.sha256(repr(list(map(base.key,trainbank))).encode()).hexdigest(),
         'eval_sha256':{k:hashlib.sha256(repr(list(map(base.key,b))).encode()).hexdigest() for k,b in evaluations.items()},
         'results':results,'seconds':time.time()-t0,'platform':platform.platform(),'numpy':np.__version__}
    Path(a.out).parent.mkdir(parents=True,exist_ok=True);Path(a.out).write_text(json.dumps(out,indent=2)+'\n')
    print(a.mode,a.seed,results,'seconds',out['seconds'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--seed',type=int,required=True)
    p.add_argument('--updates',type=int,default=1500);p.add_argument('--prefix',type=int,default=400);p.add_argument('--switch',type=int,default=1100)
    p.add_argument('--batch',type=int,default=12);p.add_argument('--groups',type=int,default=4);p.add_argument('--eval',type=int,default=64)
    p.add_argument('--sigma',type=float,default=.1);p.add_argument('--out',required=True)
    a=p.parse_args();assert 0<a.prefix<a.switch<a.updates;main(a)
