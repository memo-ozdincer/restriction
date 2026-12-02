import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F

# Ordered binary tables, values 0/1/2; token3=RPS,4=subtraction,5=query.
TABLE=np.stack([np.array([[i if i==j or (i-j)%3==1 else j for j in range(3)] for i in range(3)]),
                (np.arange(3)[:,None]-np.arange(3)[None,:])%3])

def parse(tokens):
    it=iter(tokens)
    def run():
        t=int(next(it))
        if t<3:return t
        if t==3:
            a,b=run(),run()
            return a if a==b or (a-b)%3==1 else b
        if t==4:return (run()-run())%3
        raise ValueError(t)
    v=run()
    try:next(it)
    except StopIteration:return v
    raise ValueError('unconsumed tokens')

def tree(rng,n):
    if n==1:
        v=int(rng.integers(3));return [v],v
    k=int(rng.integers(1,n));op=int(rng.integers(2))
    a,u=tree(rng,k);b,v=tree(rng,n-k)
    return [op+3]+a+b,int(TABLE[op,u,v])

def bank(rng,n,B):
    x,y=[],[]
    for _ in range(B):
        a,v=tree(rng,n);assert parse(a)==v
        x.append([5]+a);y.append(v)
    return np.array(x),np.array(y)

def pairbank(rng,n,B):
    a,b,y,z=[],[],[],[]
    for _ in range(B):
        for j in range(10000):
            x,v=tree(rng,n)
            leaves=[k for k,t in enumerate(x) if t<3]
            i,k=rng.choice(leaves,size=2,replace=False)
            q=x.copy();q[i],q[k]=q[k],q[i]
            w=parse(q)
            if v!=w:
                assert parse(x)==v and sorted(x)==sorted(q)
                a.append([5]+x);b.append([5]+q);y.append(v);z.append(w);break
        else:raise RuntimeError('unable to generate pair')
    return np.array(a),np.array(y),np.array(b),np.array(z)

def primitives():
    return np.array([[5,t,i,j] for t in (3,4) for i in range(3) for j in range(3)]),TABLE.reshape(-1)

class Model(nn.Module):
    def __init__(self,H=24,heads=4):
        super().__init__();self.H=H;self.heads=heads
        self.enc=nn.Embedding(6,H);self.n1=nn.LayerNorm(H);self.n2=nn.LayerNorm(H);self.ns=nn.LayerNorm(H)
        self.qkv=nn.Linear(H,H*3);self.proj=nn.Linear(H,H)
        self.ff=nn.Sequential(nn.Linear(H,H*2),nn.GELU(),nn.Linear(H*2,H))
        self.rel=nn.Parameter(torch.randn(heads,17)*.05);self.out=nn.Linear(H,3)
    def forward(self,x,T,noise=None):
        B,N=x.shape;H=self.H;enc=self.enc(x);h=enc
        idx=torch.arange(N,device=x.device);delta=(idx[None,:]-idx[:,None]).clamp(-8,8)+8
        bias=self.rel[:,delta][None]
        for t in range(T):
            q,k,v=self.qkv(self.n1(h+enc)).reshape(B,N,3,self.heads,H//self.heads).permute(2,0,3,1,4)
            att=F.scaled_dot_product_attention(q,k,v,attn_mask=bias,dropout_p=0.)
            h=h+self.proj(att.transpose(1,2).reshape(B,N,H))
            h=self.ns(h+self.ff(self.n2(h))+enc)
            if noise is not None:h=h+noise[t]
        return self.out(h[:,0])

def digest(m,opt):
    h=hashlib.sha256()
    for v in m.state_dict().values():h.update(v.detach().numpy().tobytes())
    for v in opt.state.values():
        for k in sorted(v):h.update(v[k].detach().numpy().tobytes())
    return h.hexdigest()

@torch.no_grad()
def predict(m,x,T):
    return torch.cat([m(torch.from_numpy(xx),T).softmax(-1) for xx in np.array_split(x,max(1,(len(x)+15)//16))]).numpy()

def stats(p,y):
    return dict(n=len(y),greedy=int((p.argmax(1)==y).sum()),expected=float(p[np.arange(len(y)),y].mean()))

def evaluate(m,full=True):
    e={}
    for n in ((2,3,4,8,16,32) if full else (4,)):
        x,y=bank(np.random.default_rng(8700+n),n,64)
        a,b,c,d=pairbank(np.random.default_rng(9700+n),n,64)
        for t in ((4,8,2*n,4*n) if full else (4,)):
            p=predict(m,x,t);pa=predict(m,a,t);pc=predict(m,c,t)
            e[f'{n}-{t}']={**stats(p,y),'pair_a':stats(pa,b),'pair_b':stats(pc,d),'pair_both':int(((pa.argmax(1)==b)&(pc.argmax(1)==d)).sum())}
    x,y=primitives();e['primitive']=stats(predict(m,x,4),y)
    return e

def main(a):
    torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.manual_seed(a.seed)
    t0=time.time();m=Model();opt=torch.optim.Adam(m.parameters(),lr=.003)
    task_rng=np.random.default_rng(a.seed+10000);action_rng=np.random.default_rng(a.seed+20000)
    hori=np.random.default_rng(a.seed+30000);nrng=torch.Generator().manual_seed(a.seed+40000)
    cnt={};fork=None;bank_hash=hashlib.sha256();B,G=16,4
    for phase,steps,mode in [('prefix',a.prefix,a.prefix_objective),('suffix',a.suffix,a.mode)]:
        cnt[phase]=dict(attempts=0,wins=0,mixed=0,updates=0,token_ticks=0,pair_ticks=0)
        C=cnt[phase]
        for step in range(steps):
            n=int(task_rng.integers(2,5));x,y=bank(task_rng,n,B)
            x=np.repeat(x,G,axis=0);y=np.repeat(y,G)
            bank_hash.update(x.tobytes()+y.tobytes())
            actions=action_rng.random(B*G);eps=.3*torch.randn(6,B*G,x.shape[1],m.H,generator=nrng)
            splits=np.argsort(hori.random((B,G)),axis=1)[:,:2]+np.arange(B)[:,None]*G
            noise='noise' in mode
            xx=torch.from_numpy(x)
            if 'horizon' in mode:
                short=splits.reshape(-1);long=np.setdiff1d(np.arange(B*G),short);order=np.concatenate([short,long])
                z=torch.cat([m(xx[ix],T,eps[:T,ix] if noise else None) for ix,T in ((short,2),(long,6))])[np.argsort(order)]
            else:z=m(xx,4,eps[:4] if noise else None)
            p=z.detach().softmax(-1).numpy();act=(actions[:,None]>p.cumsum(1)[:,:-1]).sum(1)
            r=(act==y).reshape(B,G).astype('f');adv=(r-r.mean(1,keepdims=True)).reshape(-1)
            if mode=='ce':loss=F.cross_entropy(z,torch.from_numpy(y))
            else:loss=(F.cross_entropy(z,torch.from_numpy(act),reduction='none')*torch.from_numpy(adv)).mean()
            opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step()
            C['attempts']+=B*G;C['wins']+=int(r.sum());C['mixed']+=int(((r.sum(1)>0)&(r.sum(1)<G)).sum());C['updates']+=1
            C['token_ticks']+=B*G*x.shape[1]*4;C['pair_ticks']+=B*G*x.shape[1]**2*4
        C['bank_sha256']=bank_hash.hexdigest()
        if phase=='prefix':
            fork=dict(sha256=digest(m,opt),eval=evaluate(m,False))
            print('fork',a.prefix_objective,a.seed,a.mode,fork,flush=True)
    e=evaluate(m)
    out=dict(config=vars(a),params=sum(p.numel() for p in m.parameters()),fork=fork,counts=cnt,eval=e,seconds=time.time()-t0,torch=torch.__version__,weights={k:v.detach().numpy().tolist() for k,v in m.state_dict().items()})
    Path(a.out).write_text(json.dumps(out,separators=(',',':'))+'\n')
    print('done',a.prefix_objective,a.seed,a.mode,e['4-4'],e['16-32'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--prefix-objective',choices=['rl','ce'],required=True)
    p.add_argument('--mode',choices=['fixed','noise','horizon','horizon_noise'],required=True);p.add_argument('--prefix',type=int,default=1200);p.add_argument('--suffix',type=int,default=1200);p.add_argument('--out',required=True)
    main(p.parse_args())
