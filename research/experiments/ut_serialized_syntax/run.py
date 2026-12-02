import argparse,copy,hashlib,json,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
import base

def render(x,fmt):
    it=iter(x[1:])
    def rec():
        t=int(next(it))
        if t<3:return [t]
        a,b=rec(),rec()
        if fmt=='inert':return [t,6]+a+b
        if fmt=='closing':return [t]+a+b+[6]
        return [t]+a+b
    z=[5]+rec()
    try:next(it)
    except StopIteration:return z
    raise ValueError('unused source token')

def oracle(x,fmt):
    it=iter(x[1:])
    def evaluate():
        t=int(next(it))
        if t<3:return t
        if fmt=='inert':assert next(it)==6
        a,b=evaluate(),evaluate()
        if fmt=='closing':assert next(it)==6
        return int(base.TABLE[t-3,a,b])
    v=evaluate()
    try:next(it)
    except StopIteration:return v
    raise ValueError('unused serialized token')

def cast(x,y,fmt):
    z=np.array([render(s,fmt) for s in x]);assert all(oracle(s,fmt)==v for s,v in zip(z,y));return z

class Model(base.Model):
    def __init__(self):
        super().__init__();self.enc=nn.Embedding(7,self.H)

def evaluate(m,fmt,full=True):
    e={}
    for n in ((2,3,4,8,16,32) if full else (2,3,4)):
        x,y=base.bank(np.random.default_rng(8700+n),n,64);a,b,c,d=base.pairbank(np.random.default_rng(9700+n),n,64)
        x,a,c=cast(x,y,fmt),cast(a,b,fmt),cast(c,d,fmt)
        for t in (sorted(set([4,8,2*n,4*n])) if full else (4,)):
            p,pa,pc=[base.predict(m,s,t) for s in (x,a,c)]
            e[f'{n}-{t}']={**base.stats(p,y),'pair_a':base.stats(pa,b),'pair_b':base.stats(pc,d),'pair_both':int(((pa.argmax(1)==b)&(pc.argmax(1)==d)).sum())}
    x,y=base.primitives();e['primitive']=base.stats(base.predict(m,cast(x,y,fmt),4),y);return e

def phase(m,opt,fmt,seed,phase,mode,steps):
    # Fresh deterministic suffix streams, shared by all paired suffixes and formats.
    tr=np.random.default_rng(seed+10000+(0 if phase=='prefix' else 70000))
    ar=np.random.default_rng(seed+20000+(0 if phase=='prefix' else 70000))
    pr=torch.Generator().manual_seed(seed+40000+(0 if phase=='prefix' else 70000))
    sem=hashlib.sha256();serialized=hashlib.sha256()
    C=dict(attempts=0,wins=0,mixed=0,updates=0,token_ticks=0,pair_ticks=0)
    for i in range(steps):
        maxn=2 if phase=='prefix' and i<400 else 3 if phase=='prefix' and i<1000 else 4
        n=int(tr.integers(2,maxn+1));x,y=base.bank(tr,n,16);sem.update(x.tobytes()+y.tobytes())
        x=cast(x,y,fmt);serialized.update(x.tobytes()+y.tobytes())
        x=np.repeat(x,4,axis=0);y=np.repeat(y,4)
        actions=ar.random(64);eps=.3*torch.randn(4,64,x.shape[1],m.H,generator=pr)
        z=m(torch.from_numpy(x),4,eps if mode=='noise' else None)
        p=z.detach().softmax(-1).numpy();act=(actions[:,None]>p.cumsum(1)[:,:-1]).sum(1)
        r=(act==y).reshape(16,4).astype('f');adv=(r-r.mean(1,keepdims=True)).reshape(-1)
        if mode=='ce':loss=F.cross_entropy(z,torch.from_numpy(y))
        else:loss=(F.cross_entropy(z,torch.from_numpy(act),reduction='none')*torch.from_numpy(adv)).mean()
        opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step()
        C['attempts']+=64;C['wins']+=int(r.sum());C['mixed']+=int(((r.sum(1)>0)&(r.sum(1)<4)).sum());C['updates']+=1
        C['token_ticks']+=64*x.shape[1]*4;C['pair_ticks']+=64*x.shape[1]**2*4
        if phase=='prefix' and i+1 in (400,1000,1800):print(fmt,seed,'prefix',i+1,evaluate(m,fmt,False),flush=True)
    C['semantic_bank_sha256']=sem.hexdigest();C['serialized_bank_sha256']=serialized.hexdigest();return C

def weights(m):return {k:v.detach().numpy().tolist() for k,v in m.state_dict().items()}

def main(a):
    torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.manual_seed(a.seed);t0=time.time();m=Model();opt=torch.optim.Adam(m.parameters(),lr=.003)
    C=phase(m,opt,a.format,a.seed,'prefix','ce',1800);fork=base.digest(m,opt);e=evaluate(m,a.format)
    qualify=e['primitive']['greedy']==18 and e['4-4']['greedy']>=58
    d=dict(config=vars(a),params=sum(p.numel() for p in m.parameters()),prefix=dict(counts=C,sha256=fork,eval=e,weights=weights(m)),qualifies=qualify,branches={})
    print('qualification',a.format,a.seed,qualify,e['4-4'],e['16-32'],flush=True)
    if qualify:
        snap=copy.deepcopy(m.state_dict());adam=copy.deepcopy(opt.state_dict())
        for mode in ('fixed','noise'):
            m.load_state_dict(snap);opt.load_state_dict(copy.deepcopy(adam));assert base.digest(m,opt)==fork
            c=phase(m,opt,a.format,a.seed,'suffix',mode,1200)
            d['branches'][mode]=dict(counts=c,eval=evaluate(m,a.format),weights=weights(m))
    d['seconds']=time.time()-t0;Path(a.out).write_text(json.dumps(d,separators=(',',':'))+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--format',choices=['raw','inert','closing'],required=True);p.add_argument('--out',required=True);main(p.parse_args())
