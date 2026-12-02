import argparse,copy,hashlib,json,os,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
import data

B,G=16,4
VOCAB=(4,data.V+1,data.V+1,data.V+1,data.P+1,data.P+1)
TIED={'tied6','tied1'}
PANELS=[(d,8,128) for d in range(4)]+[(d,12,128) for d in (1,3,4,6,8)]+[(d,24,128) for d in (3,6)]

def hash_state(m,opt):
    h=hashlib.sha256()
    for v in m.state_dict().values():h.update(v.detach().cpu().numpy().tobytes())
    for vs in opt.state.values():
        for k in sorted(vs):h.update(vs[k].detach().cpu().numpy().tobytes())
    return h.hexdigest()

class Block(nn.Module):
    def __init__(self,H):
        super().__init__();self.H=H
        self.n1=nn.LayerNorm(H);self.n2=nn.LayerNorm(H);self.n3=nn.LayerNorm(H)
        self.qkv=nn.Linear(H,3*H);self.proj=nn.Linear(H,H)
        self.ff=nn.Sequential(nn.Linear(H,2*H),nn.GELU(),nn.Linear(2*H,H))
    def forward(self,h,e):
        B,N,H=h.shape
        q,k,v=self.qkv(self.n1(h+e)).view(B,N,3,4,H//4).permute(2,0,3,1,4).unbind(0)
        a=F.scaled_dot_product_attention(q,k,v,dropout_p=0.).transpose(1,2).reshape(B,N,H)
        z=h+self.proj(a)
        return self.n3(z+self.ff(self.n2(z))+e)

class Model(nn.Module):
    def __init__(self,arch):
        super().__init__();self.arch=arch;self.H=16 if arch=='untied_narrow6' else 32
        self.enc=nn.Linear(sum(VOCAB),self.H);self.out=nn.Linear(self.H,data.P)
        self.blocks=nn.ModuleList([Block(self.H) for _ in range(1 if arch in TIED else 6)])
    def embed(self,x):
        return self.enc(torch.cat([F.one_hot(x[:,:,i],v) for i,v in enumerate(VOCAB)],-1).float())
    def forward(self,x,T=None,noise=None,all_loops=False):
        if T is None:T=1 if self.arch=='tied1' else 6
        assert self.arch in TIED or T<=len(self.blocks)
        e=self.embed(x);h=e;z=[]
        for t in range(T):
            h=self.blocks[0 if self.arch in TIED else t](h,e)
            if noise is not None:h=h+noise[t]
            if all_loops:z.append(self.out(h[:,0]))
        return torch.stack(z,1) if all_loops else self.out(h[:,0])

def geteval(m,full=True):
    m.eval();L=32 if m.arch in TIED else 6
    hs=[t for t in (1,2,4,6,8,12,16,24,32) if t<=L];eb={};pv={}
    def predict(x):
        with torch.no_grad():return torch.cat([m(torch.from_numpy(xx),L,all_loops=True).softmax(-1) for xx in np.array_split(x,max(1,(len(x)+15)//16))]).numpy()
    for d,n,k in PANELS if full else PANELS[:4]:
        x,y=data.bank(np.random.default_rng(91800+100*n+d),k,d,n);p=predict(x);ok=p.argmax(-1)==y[:,None];ep=p[np.arange(k)[:,None],np.arange(L)[None,:],y[:,None]]
        eb[f'{d}-{n}']=dict(n=k,correct=ok.sum(0).tolist(),expected=ep.mean(0).tolist(),ever=int(ok.any(1).sum()),persistent=np.logical_and.accumulate(ok[:,::-1],1)[:,::-1].sum(0).tolist(),bank_sha256=data.digest(x,y),all_correct=ok.astype('uint8').tolist())
    if full:
        for d,n in ((3,8),(6,12),(6,24)):
            for i,kind in enumerate(('leaf','query')):
                x,y,z,w=data.pairbank(np.random.default_rng(29500+100*n+3*d+i),64,d,n,kind)
                p=predict(x);q=predict(z);ok=p.argmax(-1)==y[:,None];ok2=q.argmax(-1)==w[:,None]
                pv[f'{d}-{n}-{kind}']=dict(n=len(y),both=(ok&ok2).sum(0).tolist(),first=ok.sum(0).tolist(),second=ok2.sum(0).tolist(),changed=(p.argmax(-1)!=q.argmax(-1)).sum(0).tolist(),bank_sha256=data.digest(x,y,z,w))
        x,y=data.bank(np.random.default_rng(93930),64,3,8);z=x.copy();rng=np.random.default_rng(33)
        for i in range(len(z)):z[i,1:]=z[i,1:][rng.permutation(8)]
        p=predict(x);q=predict(z);permutation=dict(max_probability_difference=float(np.max(abs(p-q))),same_greedy=int((p.argmax(-1)==q.argmax(-1)).sum()),total=len(x)*L)
    else:permutation=None
    return dict(panels=eb,pairs=pv,permutation=permutation,loops=hs,max_loops=L)

def init_rng(s):return np.random.default_rng(s+1000),np.random.default_rng(s+2000),torch.Generator().manual_seed(s+3000)

def clone_rng(rs):return copy.deepcopy(rs)

def train_phase(m,opt,rs,steps,objective,prefix):
    tr,ar,nr=rs;m.train();T=1 if m.arch=='tied1' else 6
    dh=hashlib.sha256();ah=hashlib.sha256();nh=hashlib.sha256();cnt=dict(updates=0,examples=0,proposals=0,wins=0,mixed=0,node_ticks=0,pair_ticks=0)
    losses=[];started=time.monotonic()
    for j in range(1,steps+1):
        # Exact cutpoints cluster=300/800/1400/2400; local=100/267/467/800.
        maxd=(0 if j<=round(steps*300/2400) else 1 if j<=round(steps*800/2400) else 2 if j<=round(steps*1400/2400) else 3) if prefix else 3
        n=int(tr.choice((6,8)));d=int(tr.integers(0,maxd+1))
        x,y=data.bank(tr,B,d,n);dh.update(x.tobytes()+y.tobytes());x=np.repeat(x,G,axis=0);y=np.repeat(y,G)
        u=ar.random(B*G);ah.update(u.tobytes());eps=torch.randn(T,B*G,n+1,m.H,generator=nr)*.3;nh.update(eps.numpy().tobytes())
        z=m(torch.from_numpy(x),T,eps if objective=='noise' else None);p=z.detach().softmax(-1).numpy();act=np.minimum((u[:,None]>p.cumsum(1)).sum(1),data.P-1);r=(act==y).astype('f').reshape(B,G);adv=(r-r.mean(1,keepdims=True)).reshape(-1)
        if objective=='ce':loss=F.cross_entropy(z,torch.from_numpy(y))
        else:loss=(F.cross_entropy(z,torch.from_numpy(act),reduction='none')*torch.from_numpy(adv)).mean()
        opt.zero_grad(set_to_none=True);loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step()
        cnt['updates']+=1;cnt['examples']+=B;cnt['proposals']+=B*G;cnt['wins']+=int(r.sum());cnt['mixed']+=int(((r.sum(1)>0)&(r.sum(1)<G)).sum());cnt['node_ticks']+=B*G*(n+1)*T;cnt['pair_ticks']+=B*G*(n+1)**2*T
        losses.append(float(loss.detach()));assert np.isfinite(losses[-1]);
        if j==steps or j % max(100,steps//4)==0:print('training',m.arch,objective,j,'/',steps,'loss',sum(losses[-100:])/len(losses[-100:]),'seconds',round(time.monotonic()-started,1),flush=True)
    return dict(**cnt,terminal_loss_mean=float(np.mean(losses)),task_sha256=dh.hexdigest(),action_sha256=ah.hexdigest(),noise_sha256=nh.hexdigest(),seconds=time.monotonic()-started)

def qual(ev):return all(ev['panels'][f'{d}-8']['correct'][5]>=116 for d in range(4))

def run(a):
    torch.set_num_threads(a.threads);torch.set_num_interop_threads(1);torch.manual_seed(a.seed)
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);m=Model(a.arch);opt=torch.optim.Adam(m.parameters(),lr=.003);rs=init_rng(a.seed)
    initial=hash_state(m,opt);initial_params=sum(x.numel() for x in m.parameters());start=time.monotonic()
    if a.smoke:
        x,y=data.bank(np.random.default_rng(7),8,3,8);z=m(torch.from_numpy(x));assert z.shape==(8,data.P);z.sum().backward();assert all(p.grad is not None for p in m.parameters());print('model fwd/bwd smoke passed',a.arch);return
    steps=800 if a.budget=='local' else 2400;suffix=200 if a.budget=='local' else 600
    counts=train_phase(m,opt,rs,steps,a.prefix,True);fork=hash_state(m,opt);e=geteval(m);qualification=qual(e) if a.arch=='tied6' else False
    print('prefix',a.arch,a.prefix,a.seed,[e['panels'][f'{d}-8']['correct'][5 if a.arch!='tied1' else 0] for d in range(4)],'qualified',qualification,flush=True)
    prefixrec=dict(fork=fork,counts=counts,eval=e,weights={k:v.detach().cpu().numpy().tolist() for k,v in m.state_dict().items()})
    record=dict(config=vars(a),params=initial_params,initial_hash=initial,prefix=prefixrec,qualified=qualification,branches={},torch=torch.__version__,numpy=np.__version__)
    if qualification:
        sd=copy.deepcopy(m.state_dict());od=copy.deepcopy(opt.state_dict());rngs=clone_rng(rs)
        for mode in ('rl','noise'):
            m.load_state_dict(sd);opt.load_state_dict(copy.deepcopy(od));rs=clone_rng(rngs);assert hash_state(m,opt)==fork
            c=train_phase(m,opt,rs,suffix,mode,False);ee=geteval(m)
            record['branches'][mode]=dict(fork=fork,counts=c,eval=ee,weights={k:v.detach().cpu().numpy().tolist() for k,v in m.state_dict().items()})
        rr=record['branches'];assert all(rr['rl']['counts'][k]==rr['noise']['counts'][k] for k in ('updates','examples','proposals','node_ticks','pair_ticks','task_sha256','action_sha256','noise_sha256'))
    record['seconds']=time.monotonic()-start;p.write_text(json.dumps(record,separators=(',',':'))+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--arch',choices=['tied6','untied6','tied1','untied_narrow6'],required=True);p.add_argument('--prefix',choices=['ce','rl'],default='ce');p.add_argument('--seed',type=int,required=True);p.add_argument('--threads',type=int,default=1);p.add_argument('--budget',choices=['local','cluster'],default='cluster');p.add_argument('--out',required=True);p.add_argument('--smoke',action='store_true');run(p.parse_args())
