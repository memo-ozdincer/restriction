import argparse, copy, hashlib, json, os, time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

C=16
W=32
HEADS=4
BATCH=24
G=8
FORK=2000
SUFFIX=600
MODES=('rl','rl_noise','ce','ce_noise')

def tables(rng,b,n,long=False):
    x=np.zeros((b,n+1,2*C+1),np.float32)
    f=np.full((b,C),-1,np.int64)
    s=np.empty(b,np.int64)
    for i in range(b):
        ids=rng.choice(C,n,replace=False)
        order=rng.permutation(ids)
        vals=np.roll(order,-1) if long else rng.permutation(order)
        f[i,order]=vals
        perm=rng.permutation(n)
        key=order[perm];val=vals[perm]
        x[i,1:, :C]=np.eye(C,dtype=np.float32)[key]
        x[i,1:, C:2*C]=np.eye(C,dtype=np.float32)[val]
        s[i]=rng.choice(ids)
        x[i,0,s[i]]=1
        x[i,0,-1]=1
    return x,f,s

def target(f,s,h):
    a=s.copy()
    for _ in range(h):a=f[np.arange(len(f)),a]
    assert (a>=0).all()
    return a

def oracle(x,h):
    x=np.asarray(x)
    result=[]
    for z in x:
        a=z[0,:C].argmax()
        dic={int(u[:C].argmax()):int(u[C:2*C].argmax()) for u in z[1:]}
        for _ in range(h):a=dic[a]
        result.append(a)
    return np.array(result)

class Block(nn.Module):
    def __init__(self,d):
        super().__init__()
        self.d=d
        self.norm=nn.LayerNorm(d)
        self.q=nn.Linear(d,d)
        self.k=nn.Linear(d,d)
        self.v=nn.Linear(d,d)
        self.proj=nn.Linear(d,d)
        self.norm2=nn.LayerNorm(d)
        self.ff=nn.Sequential(nn.Linear(d,2*d),nn.GELU(),nn.Linear(2*d,d))
    def forward(self,q,kv):
        d=self.d
        def shape(z):return z.reshape(z.shape[0],z.shape[1],HEADS,d//HEADS).transpose(1,2)
        a=self.q(self.norm(q));k=self.k(self.norm(kv));v=self.v(self.norm(kv))
        att=F.scaled_dot_product_attention(shape(a),shape(k),shape(v)).transpose(1,2).reshape(q.shape)
        h=q+self.proj(att)
        h=h+self.ff(self.norm2(h))
        return h

class Model(nn.Module):
    def __init__(self,arch,d=W):
        super().__init__()
        self.arch=arch
        self.d=d
        self.enc=nn.Linear(2*C+1,d)
        self.block=Block(d)
        self.final=nn.LayerNorm(d)
        self.out=nn.Linear(d,C)
    def forward(self,x,hops,noise=None,trajectory=False):
        e=self.enc(x)
        q=e[:,:1]
        rows=e[:,1:]
        z=torch.cat((q,rows),1)
        outs=[]
        for t in range(hops):
            if self.arch=='static':
                # Dynamic query only. All static records and the query are
                # visible in one full attention read; no exact key match mask.
                z=self.block(z[:,:1],torch.cat((z[:,:1],rows),1))
            else:
                # Input reinjection into memory records, not into the
                # query: starting ID shouldn't overwrite its current pointer.
                zz=torch.cat((z[:,:1],z[:,1:]+rows),dim=1)
                z=self.block(zz,zz)
            if noise is not None:z=z+noise[t]
            if trajectory:outs.append(self.out(self.final(z[:,0])))
        return torch.stack(outs,1) if trajectory else self.out(self.final(z[:,0]))

def digest(m,opt=None):
    hh=hashlib.sha256()
    for p in m.parameters():hh.update(p.detach().numpy().tobytes())
    if opt is not None:
        for v in opt.state.values():
            for k in sorted(v):hh.update(v[k].detach().numpy().tobytes())
    return hh.hexdigest()

def bank(n,h,kind='random',N=256):
    # Bank independent of training seeds and objective/architecture.
    rng=np.random.default_rng(98100+100*n+h+int(kind=='long')*30000)
    x,f,s=tables(rng,N,n,kind=='long')
    y=target(f,s,h)
    assert np.array_equal(oracle(x,h),y)
    return x,f,s,y

@torch.no_grad()
def eval_bank(m,n,h,kind='random',N=256):
    x,f,s,y=bank(n,h,kind,N)
    logits=torch.cat([m(torch.from_numpy(z),h,trajectory=True) for z in np.array_split(x,max(1,N//32))],0)
    preds=logits.argmax(-1).numpy()
    p=logits[:,-1].softmax(-1).numpy()
    traj=preds==np.stack([target(f,s,j+1) for j in range(h)],1)
    expected=p[np.arange(N),y]
    # The target can trivially wrap to start; report non-start accuracy too.
    mask=y!=s
    return dict(N=N,correct=int(traj[:,-1].sum()),expected=float(expected.mean()),
                traj_correct=traj.sum(0).tolist(),all_steps=int(traj.all(1).sum()),
                no_wrap_n=int(mask.sum()),no_wrap_correct=int(traj[mask,-1].sum()),
                bank_sha256=hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest())

@torch.no_grad()
def cf(m,n=16,h=11,N=512):
    rng=np.random.default_rng(65500+n+h)
    x,f,s=tables(rng,N,n,True)
    y=target(f,s,h)
    z=x.copy();ff=f.copy()
    for i in range(N):
        # Swap two record values (preserves all row keys and successor multiset).
        j,k=rng.choice(n,2,replace=False)+1
        z[i,[j,k],C:2*C]=z[i,[k,j],C:2*C]
        a,b=z[i,[j,k],:C].argmax(1)
        ff[i,[a,b]]=ff[i,[b,a]]
    yy=target(ff,s,h);mask=y!=yy
    assert np.array_equal(oracle(z,h),yy)
    a=torch.cat([m(torch.from_numpy(t),h) for t in np.array_split(x[mask],max(1,int(mask.sum())//32))]).argmax(-1).numpy()
    b=torch.cat([m(torch.from_numpy(t),h) for t in np.array_split(z[mask],max(1,int(mask.sum())//32))]).argmax(-1).numpy()
    xp=x[:32].copy()
    for i in range(32):xp[i,1:]=xp[i,1:][rng.permutation(n)]
    orig=m(torch.from_numpy(x[:32]),h).numpy();perm=m(torch.from_numpy(xp),h).numpy()
    return dict(N=int(mask.sum()),both=int(((a==y[mask])&(b==yy[mask])).sum()),changed=int((a!=b).sum()),
                first=int((a==y[mask]).sum()),second=int((b==yy[mask]).sum()),
                permutation_max_difference=float(np.max(np.abs(orig-perm))),
                permutation_same_greedy=int((orig.argmax(1)==perm.argmax(1)).sum()),
                bank_sha256=hashlib.sha256(x[mask].tobytes()+z[mask].tobytes()+y[mask].tobytes()+yy[mask].tobytes()).hexdigest())

def evaluate(m,full=True):
    ans={}
    cases=[(8,h,'random') for h in (1,2,3,4)]
    if full:cases += [(8,h,'random') for h in (5,7,11,17,31)]+[(16,h,'random') for h in (1,4,7,11,17,31)]+[(16,h,'long') for h in (7,11,15,17,31)]
    for n,h,kind in cases:ans[f'{n}-{h}-{kind}']=eval_bank(m,n,h,kind)
    if full:ans['counterfactual']=cf(m)
    return ans

def update(m,opt,objective,h,dr,ar,pr,cnt):
    x,f,s=tables(dr,BATCH,8)
    y=target(f,s,h)
    if cnt['updates']%200==0:assert np.array_equal(oracle(x,h),y)
    cnt['data_digest'].update(x.tobytes()+y.tobytes()+bytes([h]))
    x=np.repeat(x,G,0);y=np.repeat(y,G)
    n=x.shape[1]; dyn=1 if m.arch=='static' else n
    eps=.25*torch.randn(h,len(x),dyn,m.d,generator=pr)
    cnt['noise_digest'].update(eps.numpy().tobytes())
    logits=m(torch.from_numpy(x),h,noise=eps if objective.endswith('noise') else None)
    pp=logits.detach().softmax(-1).numpy()
    u=ar.random(len(x))
    cnt['action_digest'].update(u.tobytes())
    act=np.minimum((u[:,None]>np.cumsum(pp,axis=1)).sum(1),C-1)
    scores=(act==y).astype('f').reshape(BATCH,G)
    adv=(scores-scores.mean(1,keepdims=True)).reshape(-1)
    if objective.startswith('ce'):loss=F.cross_entropy(logits,torch.from_numpy(y))
    else:loss=(F.cross_entropy(logits,torch.from_numpy(act),reduction='none')*torch.from_numpy(adv)).mean()
    opt.zero_grad();loss.backward()
    norm=nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step()
    cnt['updates']+=1;cnt['attempts']+=len(x);cnt['wins']+=int(scores.sum())
    cnt['mixed']+=int(((scores.sum(1)>0)&(scores.sum(1)<G)).sum())
    cnt['nonzero_grad']+=int(norm>1e-10)
    cnt['node_ticks']+=len(x)*h*dyn;cnt['attention_pair_ticks']+=len(x)*h*dyn*n

def counters():
    return {**dict(updates=0,attempts=0,wins=0,mixed=0,nonzero_grad=0,node_ticks=0,attention_pair_ticks=0),
            **{k:hashlib.sha256() for k in ('data_digest','noise_digest','action_digest')}}

def seal(c):
    return {k:v.hexdigest() if hasattr(v,'hexdigest') else v for k,v in c.items()}

def train_rng(seed):
    return np.random.default_rng(seed+10000),np.random.default_rng(seed+20000),torch.Generator().manual_seed(seed+30000)

def save_json(path,z):Path(path).write_text(json.dumps(z,sort_keys=True,separators=(',',':'))+'\n')

def prefix(a):
    t=time.time()
    torch.manual_seed(a.seed)
    m=Model(a.arch);opt=torch.optim.Adam(m.parameters(),lr=.003)
    init=digest(m,opt);cnt=counters();dr,ar,pr=train_rng(a.seed)
    for i in range(1,FORK+1):
        h=1 if i<=800 else int(dr.integers(1,5))
        update(m,opt,a.obj,h,dr,ar,pr,cnt)
        if i in (400,800,1200,1600,2000):
            e=evaluate(m,False)
            print('prefix',a.arch,a.seed,a.obj,i,[round(v['correct']/v['N'],3) for v in e.values()],flush=True)
    ev=evaluate(m)
    qualify=all(ev[f'8-{h}-random']['correct']/ev[f'8-{h}-random']['N']>=.9 for h in (1,2,3,4))
    fork=digest(m,opt)
    base=Path(a.out);base.parent.mkdir(exist_ok=True,parents=True)
    ckpt=dict(model=m.state_dict(),opt=opt.state_dict(),dr=dr.bit_generator.state,ar=ar.bit_generator.state,pr=pr.get_state(),fork=fork)
    torch.save(ckpt,base.with_suffix('.pt'))
    save_json(base,dict(arch=a.arch,source=a.obj,seed=a.seed,init=init,fork=fork,params=sum(p.numel() for p in m.parameters()),qualified=qualify,counts=seal(cnt),eval=ev,seconds=time.time()-t,torch=torch.__version__))
    print('qualification',base,qualify,flush=True)

def suffix(a):
    t=time.time()
    rec=json.loads(Path(a.base).read_text())
    if not rec['qualified']:return
    ckpt=torch.load(Path(a.base).with_suffix('.pt'),weights_only=False)
    m=Model(rec['arch']);opt=torch.optim.Adam(m.parameters(),lr=.003)
    m.load_state_dict(ckpt['model']);opt.load_state_dict(ckpt['opt'])
    assert digest(m,opt)==ckpt['fork']==rec['fork']
    dr,ar,pr=train_rng(rec['seed']);dr.bit_generator.state=ckpt['dr'];ar.bit_generator.state=ckpt['ar'];pr.set_state(ckpt['pr'])
    cnt=counters()
    for i in range(SUFFIX):
        h=int(dr.integers(1,5));update(m,opt,a.obj,h,dr,ar,pr,cnt)
    base=Path(a.out);base.parent.mkdir(exist_ok=True,parents=True)
    torch.save(m.state_dict(),base.with_suffix('.pt'))
    save_json(base,dict(arch=rec['arch'],source=rec['source'],seed=rec['seed'],obj=a.obj,
                         fork=rec['fork'],params=rec['params'],counts=seal(cnt),eval=evaluate(m),seconds=time.time()-t,final=digest(m),torch=torch.__version__))
    print('suffix',base,flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=('prefix','suffix'));p.add_argument('--arch',choices=('global','static'));p.add_argument('--seed',type=int);p.add_argument('--obj',choices=MODES,required=True);p.add_argument('--base');p.add_argument('--out',required=True);a=p.parse_args()
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    (prefix if a.phase=='prefix' else suffix)(a)
if __name__=='__main__':main()
