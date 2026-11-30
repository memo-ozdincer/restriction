#!/usr/bin/env python3
"""Full-word addition with no partial or token-level reward."""
import argparse,hashlib,json,math,time
from pathlib import Path
import numpy as np

MODES=('fixed','noise10','noise30','logit')
SIGMA={'noise10':.1,'noise30':.3}

def tasks(rng,n,width,kind='balanced'):
    a=rng.integers(2,size=(n,width),dtype=np.int64)
    b=rng.integers(2,size=(n,width),dtype=np.int64)
    cin=rng.integers(2,size=n,dtype=np.int64)
    if kind!='random':
        lag=rng.integers(width+1,size=n) if kind=='balanced' else np.full(n,width)
        target=rng.integers(2,size=n)
        for i,k in enumerate(lag):
            if k: b[i,width-k:]=1-a[i,width-k:]
            if k==width:cin[i]=target[i]
            else:a[i,width-1-k]=b[i,width-1-k]=target[i]
    shifts=np.arange(width,dtype=np.int64)
    total=(a<<shifts).sum(axis=1)+(b<<shifts).sum(axis=1)+cin
    y=(total[:,None]>>np.arange(width+1))&1
    if kind!='random':assert np.array_equal(y[:,-1],target)
    x=np.zeros((n,width+1,4),np.float32)
    x[:,1:,0]=a;x[:,1:,1]=b;x[:,0,2]=1;x[:,0,3]=cin
    return x,y

def scalar_value(x):
    """Independent ripple arithmetic using integer shifts and carry recurrence."""
    carry=int(x[0,3]);total=0
    for i,(a,b,_,_) in enumerate(x[1:]):
        z=int(a)+int(b)+carry;total|=(z%2)<<i;carry=z//2
    return total|(carry<<(len(x)-1))

def verify(x,bits):
    return sum(int(b)<<i for i,b in enumerate(bits))==scalar_value(x)

def init(rng,c):
    return {'self':rng.normal(0,.3/math.sqrt(c),(c,c)).astype('f'),
            'near':rng.normal(0,.3/math.sqrt(c),(c,c)).astype('f'),
            'obs':rng.normal(0,.4,(4,c)).astype('f'),'bias':np.zeros(c,'f'),
            'sum':rng.normal(0,.3/math.sqrt(c),c).astype('f'),'sum_b':np.zeros(1,'f'),
            'carry':rng.normal(0,.3/math.sqrt(c),c).astype('f'),'carry_b':np.zeros(1,'f')}

def sigmoid(x):return np.exp(-np.logaddexp(0.,-x))

def forward(w,x,ticks,noise=None,cache=False,logit_noise=None):
    B,N,_=x.shape;C=len(w['sum']);h=np.zeros((B,N,C),'f');bx=x@w['obs']+w['bias'];history=[]
    for t in range(ticks):
        prev=h;near=np.zeros_like(h);near[:,1:]=h[:,:-1]
        z=np.tanh(prev@w['self']+near@w['near']+bx)
        if cache:history.append((prev,near,z))
        h=z if noise is None else z+noise[t]
    logits=np.concatenate([h[:,1:]@w['sum']+w['sum_b'][0],(h[:,-1]@w['carry']+w['carry_b'][0])[:,None]],axis=1)
    if logit_noise is not None:logits+=logit_noise
    return sigmoid(logits),logits,(history,x,h)

def backward(w,ca,dl):
    history,x,h=ca;C=len(w['sum']);g={k:np.zeros_like(v) for k,v in w.items()}
    g['sum']=h[:,1:].reshape(-1,C).T@dl[:,:-1].reshape(-1)
    g['sum_b'][0]=dl[:,:-1].sum()
    g['carry']=h[:,-1].T@dl[:,-1];g['carry_b'][0]=dl[:,-1].sum()
    dh=np.zeros_like(h);dh[:,1:]=dl[:,:-1,None]*w['sum'];dh[:,-1]+=dl[:,-1,None]*w['carry']
    for prev,near,z in reversed(history):
        raw=dh*(1-z*z);flat=raw.reshape(-1,C)
        g['self']+=prev.reshape(-1,C).T@flat;g['near']+=near.reshape(-1,C).T@flat
        g['obs']+=x.reshape(-1,4).T@flat;g['bias']+=flat.sum(0)
        dh=raw@w['self'].T;dh[:,:-1]+=raw[:,1:]@w['near'].T
    return g

def update(w,m,v,g,t,lr):
    norm=math.sqrt(sum(float(np.sum(u*u)) for u in g.values()));scale=min(1.,1/max(norm,1e-12))
    for k in w:
        grad=g[k]*scale;m[k]=.9*m[k]+.1*grad;v[k]=.999*v[k]+.001*grad*grad
        w[k]-=lr*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
    return norm

def batch(w,x,y,groups,mode,arng,nrng):
    B0=len(x);x=np.repeat(x,groups,axis=0);y=np.repeat(y,groups,axis=0)
    B,N,_=x.shape;C=len(w['sum'])
    eps=nrng.standard_normal((6,B,N,C),dtype=np.float32)
    lnoise=nrng.standard_normal((B,N),dtype=np.float32)
    _,cl,_=forward(w,x,6);_,pl,_=forward(w,x,6,.3*eps)
    dif=pl-cl;sd1=float(np.sqrt(np.mean(dif[:,:-1]**2)));sd2=float(np.sqrt(np.mean(dif[:,-1]**2)))
    lnoise[:,:-1]*=sd1;lnoise[:,-1]*=sd2
    p,_,ca=forward(w,x,6,eps*SIGMA[mode] if mode in SIGMA else None,True,lnoise if mode=='logit' else None)
    acts=(arng.random(p.shape)<p).astype(np.int64)
    wins=np.all(acts==y,axis=1)
    assert np.array_equal(wins,[verify(a,b) for a,b in zip(x,acts)])
    scores=wins.reshape(B0,groups).astype('f');adv=(scores-scores.mean(1,keepdims=True)).reshape(-1)
    dl=(p-acts.astype('f'))*adv[:,None]/B
    g=backward(w,ca,dl)
    return g,{'attempts':B,'wins':int(wins.sum()),'mixed':int(np.sum((scores.sum(1)>0)&(scores.sum(1)<groups))),
              'forward_ticks':18*B,'backward_ticks':6*B,'sum_noise_rms':sd1,'carry_noise_rms':sd2}

def evaluate(w,width,kind,ticks,n,seed):
    x,y=tasks(np.random.default_rng(seed),n,width,kind)
    assert all(verify(a,b) for a,b in zip(x,y))
    u=np.random.default_rng(seed+45678).random(y.shape);out={}
    for t in ticks:
        p,_,_=forward(w,x,t)
        q=np.where(y,p,1-p).astype(np.float64)
        sampled=(u<p).astype(np.int64);wins=np.all(sampled==y,axis=1)
        assert np.array_equal(wins,[verify(a,b) for a,b in zip(x,sampled)])
        out[str(t)]={'exact':float(np.prod(q,axis=1).mean()),'sampled':int(wins.sum()),'n':n,
                     'greedy':int(np.all((p>.5)==y,axis=1).sum()),'mean_bit_accuracy':float(q.mean()),
                     'per_bit_exact':q.mean(0).tolist(),'carry_exact':float(q[:,-1].mean())}
    return out

def hash_state(w,m,v):return hashlib.sha256(b''.join(a.tobytes() for d in (w,m,v) for a in d.values())).hexdigest()

def train(a):
    t0=time.monotonic();w=init(np.random.default_rng(a.seed),a.channels)
    m={k:np.zeros_like(v) for k,v in w.items()};v={k:np.zeros_like(z) for k,z in w.items()}
    initial=hash_state(w,m,v);fork=None;history=[];tot={k:0 for k in ('attempts','wins','mixed','forward_ticks','backward_ticks')}
    trng=np.random.default_rng(a.seed+10000);arng=np.random.default_rng(a.seed+20000);nrng=np.random.default_rng(a.seed+30000)
    width_counts={str(i):0 for i in range(1,6)}
    for j in range(1,a.updates+1):
        maxwidth=min(5,1+(j-1)//300)
        width=int(trng.integers(1,maxwidth+1));width_counts[str(width)]+=1
        x,y=tasks(trng,a.batch,width,'random')
        mode='fixed' if j<=a.prefix else a.mode
        g,s=batch(w,x,y,a.groups,mode,arng,nrng);gn=update(w,m,v,g,j,a.lr)
        for k in tot:tot[k]+=s[k]
        if j==a.prefix:fork=hash_state(w,m,v)
        if j in (a.prefix,a.updates) or j%200==0:
            history.append(dict(update=j,native=evaluate(w,5,'random',[6],a.eval_n,91005)['6'],
                                width1=evaluate(w,1,'random',[6],a.eval_n,91001)['6'],counts=dict(tot),grad_norm=gn,
                                sum_noise_rms=s['sum_noise_rms'],carry_noise_rms=s['carry_noise_rms']))
    ev={}
    for width in (5,8,16,32):
        for kind in ('balanced','random','propagate'):
            ev[f'{width}-{kind}']=evaluate(w,width,kind,[6,12,18,24,32,48,64],a.eval_n,90000+width+1000*('balanced','random','propagate').index(kind))
    out=dict(config=vars(a),initial_hash=initial,fork_hash=fork,history=history,counts=tot,width_counts=width_counts,eval=ev,weights={k:z.tolist() for k,z in w.items()},seconds=time.monotonic()-t0)
    path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(out,indent=2)+'\n')
    print(a.mode,a.seed,round(out['seconds'],2),{f'{k}/{t}':round(ev[k][str(t)]['exact'],3) for k,t in [('5-balanced',6),('8-balanced',12),('16-balanced',32),('32-balanced',64)]},flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--out',required=True)
    p.add_argument('--updates',type=int,default=4000);p.add_argument('--prefix',type=int,default=2400);p.add_argument('--batch',type=int,default=24);p.add_argument('--groups',type=int,default=16);p.add_argument('--channels',type=int,default=16);p.add_argument('--lr',type=float,default=.003);p.add_argument('--eval-n',type=int,default=512)
    a=p.parse_args();assert 0<a.prefix<a.updates and a.groups>1;train(a)
if __name__=='__main__':main()
