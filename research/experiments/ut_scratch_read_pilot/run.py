import argparse, copy, hashlib, json, time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from oracle_replay import oracle,tasks,pairs,check_hash

def exhaustive(w):
    x=np.array([[s]+[3+((i>>j)&1) for j in range(w)] for s in range(3) for i in range(2**w)])
    return x,oracle(x)

class ReadController(nn.Module):
    def __init__(self,H=16):
        super().__init__();self.H=H
        self.initial=nn.Embedding(3,H);self.memory=nn.Embedding(3,H)
        self.query=nn.Linear(H,H);self.key=nn.Linear(H,H)
        self.offset=nn.Linear(H,1);self.address=nn.Linear(H,1)
        self.log_sigma=nn.Parameter(torch.tensor(0.))
        self.cell=nn.GRUCell(H,H);self.head=nn.Linear(H,3)
    def forward(self,x,T,hard,draw=None,trace=False):
        B,N=x.shape;h=self.initial(x[:,0]);p=self.address(h).squeeze(-1)
        tokens=torch.cat([x[:,1:]-3,torch.full((B,1),2,dtype=torch.long)],dim=1)
        mem=self.memory(tokens);keys=self.key(mem);idx=torch.arange(N,dtype=h.dtype)
        sigma2=self.log_sigma.clamp(-1.6,1.4).mul(2).exp()
        read_lp=h.new_zeros(B);logs=[];addresses=[]
        for t in range(T):
            center=p+self.offset(h).squeeze(-1)
            query=self.query(h)
            scores=torch.einsum('bnd,bd->bn',keys,query)/(self.H**.5)-.5*(idx[None]-center[:,None]).square()/sigma2
            probs=F.softmax(scores,dim=-1)
            if hard:
                if draw is None:
                    chosen=probs.argmax(-1)
                else:
                    chosen=(draw[t,:,None]>probs.detach().cumsum(-1)).sum(-1).clamp_max(N-1)
                read_lp=read_lp+F.log_softmax(scores,-1).gather(1,chosen[:,None]).squeeze(1)
                p=chosen.to(h.dtype);r=mem[torch.arange(B),chosen]
            else:
                p=(probs*idx).sum(-1);r=torch.einsum('bn,bnd->bd',probs,mem)
            h=self.cell(r,h)
            if trace: logs.append(self.head(h));addresses.append(p)
        if trace:return torch.stack(logs),torch.stack(addresses)
        return self.head(h),read_lp

def native(model,hard):
    cells={};total=0.;n=0;g=0
    with torch.no_grad():
        for w in range(1,5):
            x,y=exhaustive(w);p=F.softmax(model(torch.from_numpy(x),6,hard)[0],-1).numpy()
            z=dict(expected=float(p[np.arange(len(y)),y].mean()),greedy=int((p.argmax(-1)==y).sum()),n=len(y))
            cells[str(w)]=z;total+=z['expected']*z['n'];n+=z['n'];g+=z['greedy']
    return dict(expected=total/n,greedy=g,n=n,cells=cells,qualified=(cells['1']['greedy']==6 and total/n>=.95))

def evaluate(model,hard):
    out=dict(native=native(model,hard),lengths={})
    with torch.no_grad():
        for w in (6,8,16,32):
            x,y=tasks(np.random.default_rng(57600+w),96,w);a,b=pairs(w,96,57700+w);ya=oracle(a);yb=oracle(b)
            X=np.concatenate([x,a,b]);z,addr=model(torch.from_numpy(X),4*w,hard,trace=True)
            p=F.softmax(z,-1).numpy();addr=addr.numpy()
            r={'bank_hash':check_hash(X,np.concatenate([y,ya,yb])),'ticks':{}}
            for T in (6,2*w,4*w):
                px,pa,pb=np.split(p[T-1],3);g=px.argmax(-1)
                r['ticks'][str(T)]=dict(expected=float(px[np.arange(len(y)),y].mean()),greedy=int((g==y).sum()),n=len(y),pair_both_correct=int(((pa.argmax(-1)==ya)&(pb.argmax(-1)==yb)).sum()),pair_n=len(y))
            if w==32:
                r['trace']=[dict(input=x[i].tolist(),true=int(y[i]),address=addr[:64,i].tolist(),predictions=p[:64,i].argmax(-1).tolist()) for i in range(3)]
                early=p[2*w-1,:96].argmax(-1)==y;late=p[4*w-1,:96].argmax(-1)==y
                r['early_correct_then_wrong']=int((early&~late).sum());r['early_correct']=int(early.sum())
            out['lengths'][str(w)]=r
    return out

def digest(m,opt):
    z=hashlib.sha256()
    for p in m.state_dict().values():z.update(p.detach().numpy().tobytes())
    for row in opt.state.values():
        for k in sorted(row):z.update(row[k].detach().numpy().tobytes())
    return z.hexdigest()

def setup(seed):
    torch.manual_seed(seed);m=ReadController();opt=torch.optim.Adam(m.parameters(),lr=.003)
    rs=[np.random.default_rng(seed+k) for k in (10000,20000,30000)]
    return m,opt,*rs

def counts():return dict(attempts=0,wins=0,mixed=0,updates=0,read_ticks=0,address_score_ticks=0)

def step(m,opt,tr,ar,rr,c,h,maxwidth,hard,ce=False):
    w=int(tr.integers(1,maxwidth+1));x,y=tasks(tr,24,w)
    h[0].update(x.tobytes());h[0].update(y.tobytes())
    x=np.repeat(x,8,0);y=np.repeat(y,8)
    u=ar.random(len(x));read=rr.random((6,len(x))).astype('f')
    h[1].update(u.tobytes());h[2].update(read.tobytes())
    logit,lp=m(torch.from_numpy(x),6,hard,torch.from_numpy(read))
    p=F.softmax(logit.detach(),-1).numpy();act=(u[:,None]>p.cumsum(-1)).sum(-1).clip(0,2)
    r=(act==y).astype('f').reshape(-1,8);adv=torch.from_numpy((r-r.mean(1,keepdims=True)).reshape(-1))
    if ce:loss=F.cross_entropy(logit,torch.from_numpy(y))
    else:
        xent=F.cross_entropy(logit,torch.from_numpy(act),reduction='none')
        loss=((xent-lp if hard else xent)*adv).mean()
    opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step()
    c['attempts']+=len(x);c['wins']+=int(r.sum());c['mixed']+=int(((r.sum(1)>0)&(r.sum(1)<8)).sum());c['updates']+=1
    c['read_ticks']+=6*len(x);c['address_score_ticks']+=6*len(x)*(w+1)

def weights(m):return {k:v.detach().numpy().tolist() for k,v in m.state_dict().items()}

def main(a):
    torch.set_num_threads(1);torch.set_num_interop_threads(1);t0=time.time()
    m,opt,tr,ar,rr=setup(a.seed);init=digest(m,opt);ce=a.mode=='ce';hard=a.mode=='hard';c=counts();h=[hashlib.sha256() for _ in range(3)]
    for i in range(1,1801):
        step(m,opt,tr,ar,rr,c,h,min(4,1+(i-1)//300),hard,ce)
        if i%300==0:print(a.seed,a.mode,i,native(m,hard),flush=True)
    q=native(m,hard);R=dict(seed=a.seed,mode=a.mode,parameters=sum(v.numel() for v in m.parameters()),init=init,qualification=q,counts=c,hashes=[z.hexdigest() for z in h],fork=digest(m,opt),weights=weights(m),eval=evaluate(m,hard),suffix={})
    if ce and q['qualified']:
        R['converted_hard_frozen']=evaluate(m,True)
        state=(copy.deepcopy(m.state_dict()),copy.deepcopy(opt.state_dict()),*[copy.deepcopy(r.bit_generator.state) for r in (tr,ar,rr)])
        for md in ('soft','hard'):
            m,opt,tr,ar,rr=setup(a.seed);m.load_state_dict(state[0]);opt.load_state_dict(copy.deepcopy(state[1]))
            assert digest(m,opt)==R['fork']
            for r,s in zip((tr,ar,rr),state[2:]):r.bit_generator.state=copy.deepcopy(s)
            c=counts();h=[hashlib.sha256() for _ in range(3)]
            for i in range(800):step(m,opt,tr,ar,rr,c,h,4,md=='hard')
            R['suffix'][md]=dict(fork=R['fork'],weights=weights(m),eval=evaluate(m,md=='hard'),counts=c,hashes=[z.hexdigest() for z in h])
            print(a.seed,a.mode,md,R['suffix'][md]['eval']['native'],R['suffix'][md]['eval']['lengths']['32']['ticks']['64'],flush=True)
    R['seconds']=time.time()-t0;Path(a.out).write_text(json.dumps(R,separators=(',',':'))+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--mode',choices=('soft','hard','ce'),required=True);p.add_argument('--out',required=True);main(p.parse_args())
