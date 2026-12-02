#!/usr/bin/env python3
"""Reduced paper p-hop induction: no input dependency graph or intermediate targets."""
import argparse, hashlib, json, math, os, time
from pathlib import Path
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F

NATIVE=24; D=32; HEADS=4; TRAIN_LOOPS=6; BATCH=24; G=4

def literal(x,p):
    i=len(x)-1; path=[i]
    for _ in range(p):
        j=i-1
        while j>=0 and x[j]!=x[i]: j-=1
        if j<0 or j+1>=i:return None,path
        i=j+1;path.append(i)
    return int(x[i]),path

def exact(x,p):
    # Independent O(n) predecessor table, no intermediate information to model.
    prev=np.full(len(x),-1);seen={}
    for i,c in enumerate(x):
        if int(c) in seen: prev[i]=seen[int(c)]+1
        seen[int(c)]=i
    i=len(x)-1
    for _ in range(p):
        j=int(prev[i])
        if j<0 or j>=i:return None
        i=j
    return int(x[i])

def plant(rng,n,p):
    q=int(rng.integers(p+1,min((n-1)//2-1,max(p+2,10))+1))
    syms=[int(rng.integers(4))]
    for _ in range(q):
        a=int(rng.integers(3));syms.append(a+(a>=syms[-1]))
    gaps=rng.multinomial(n-2*q-1,np.full(q+1,1/(q+1)))
    x=list(rng.integers(4,size=gaps[0]))
    for j,h in enumerate(reversed(range(q))):
        x += [syms[h],syms[h+1]]
        fill=rng.integers(3,size=gaps[j+1]);x += list(fill+(fill>=syms[h]))
    x += [syms[0]]
    x=np.asarray(x,dtype=np.int64)
    assert len(x)==n and exact(x,q)==syms[q]
    assert literal(x,p)[0]==syms[p] and exact(x,p)==syms[p]
    return x,syms[p]

def dataset(rng,n,ps):
    a=[plant(rng,n,int(p)) for p in ps]
    return np.stack([x for x,y in a]),np.asarray([y for x,y in a],dtype=np.int64)

def counterfactual_bank(rng,n,p,N):
    a=[];b=[];ya=[];yb=[];attempts=0
    while len(a)<N:
        x,y=plant(rng,n,p);_,path=literal(x,p)
        # Change a necessary matching token or its readout, not the final query token.
        x2=x.copy();k=int(rng.choice(path[1:]));k=k-int(rng.integers(2));j=int(rng.integers(n-1))
        x2[k],x2[j]=x2[j],x2[k];z=exact(x2,p);attempts+=1
        if z is None or z==y: continue
        assert literal(x2,p)[0]==z and np.array_equal(np.sort(x),np.sort(x2)) and x[-1]==x2[-1]
        a.append(x);b.append(x2);ya.append(y);yb.append(z)
    return np.stack(a),np.stack(b),np.array(ya),np.array(yb),attempts

def iid_bank(rng,n,p,N):
    xs=[];ys=[];attempts=0
    while len(xs)<N:
        x=rng.integers(4,size=n);y=exact(x,p);attempts+=1
        if y is None:continue
        assert literal(x,p)[0]==y;xs.append(x);ys.append(y)
    return np.stack(xs),np.array(ys),attempts

def sha(*arrays):
    h=hashlib.sha256()
    for x in arrays:h.update(np.ascontiguousarray(x).tobytes())
    return h.hexdigest()

class Block(nn.Module):
    def __init__(self):
        super().__init__();self.ln=nn.LayerNorm(D);self.qkv=nn.Linear(D,3*D);self.out=nn.Linear(D,D)
        self.ln2=nn.LayerNorm(D);self.ff=nn.Sequential(nn.Linear(D,2*D),nn.GELU(),nn.Linear(2*D,D));self.final=nn.LayerNorm(D)
    def forward(self,h):
        B,N,_=h.shape;K=D//HEADS
        q,k,v=self.qkv(self.ln(h)).reshape(B,N,3,HEADS,K).permute(2,0,3,1,4)
        pos=torch.arange(N,device=h.device,dtype=h.dtype)[:,None]*10000**(-torch.arange(0,K,2,device=h.device,dtype=h.dtype)/K)[None,:]
        c=pos.cos()[None,None];s=pos.sin()[None,None]
        def rot(x):
            a,b=x[...,::2],x[...,1::2];return torch.stack((a*c-b*s,b*c+a*s),dim=-1).flatten(-2)
        z=F.scaled_dot_product_attention(rot(q),rot(k),v,is_causal=True).transpose(1,2).reshape(B,N,D)
        h=h+self.out(z);h=h+self.ff(self.ln2(h));return self.final(h)

class Model(nn.Module):
    def __init__(self):
        super().__init__();self.emb=nn.Embedding(4,D);self.p_emb=nn.Linear(2,D);self.block=Block();self.read=nn.Linear(D,4)
    def forward(self,x,p,loops,noise=None):
        inp=self.emb(x)
        p=torch.stack((p.float()/32,p.float().log2()/5),dim=-1);inp=inp.clone();inp[:,-1]+=self.p_emb(p)
        h=torch.zeros_like(inp);outs=[]
        for t in range(loops):
            h=self.block(h+inp)
            outs.append(self.read(h[:,-1]))
            if noise is not None and t<loops-1:h=h+noise[t]
        return torch.stack(outs,dim=1)

def train(args):
    torch.manual_seed(args.seed);rng=np.random.default_rng(args.seed);nr=torch.Generator().manual_seed(args.seed+10000);ar=torch.Generator().manual_seed(args.seed+20000)
    m=Model();opt=torch.optim.Adam(m.parameters(),lr=.002);initial=sha(*[v.detach().numpy() for v in m.state_dict().values()]);h=hashlib.sha256();logs=[];t0=time.monotonic();Gnow=G if args.objective=='rl' else 1
    for step in range(args.steps):
        mx=1 if step<args.steps//5 else 2 if step<2*args.steps//5 else 4
        p=rng.integers(1,mx+1,size=BATCH);x,y=dataset(rng,NATIVE,p);h.update(x.tobytes()+p.tobytes()+y.tobytes())
        x=torch.tensor(x).repeat_interleave(Gnow,0);p=torch.tensor(p).repeat_interleave(Gnow,0);yt=torch.tensor(y).repeat_interleave(Gnow,0)
        noise=torch.randn(TRAIN_LOOPS-1,len(x),NATIVE,D,generator=nr)*.3
        logits=m(x,p,TRAIN_LOOPS,noise if args.arm=='noise' else None)[:,-1]
        if args.objective=='ce':loss=F.cross_entropy(logits,yt)
        else:
            lp=logits.log_softmax(-1);u=torch.rand(len(x),1,generator=ar);a=(lp.detach().exp().cumsum(-1)<u).sum(-1).clamp_max(3)
            rew=(a==yt).float().reshape(BATCH,Gnow);adv=rew-rew.mean(-1,keepdim=True);loss=-(lp.gather(-1,a[:,None]).squeeze(-1)*adv.flatten()).mean()
        opt.zero_grad(set_to_none=True);loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step()
        if (step+1)%200==0 or step+1==args.steps:
            log=dict(step=step+1,loss=float(loss.detach()),greedy=int((logits.argmax(-1)==yt).sum()),n=len(x),maxp=mx,seconds=time.monotonic()-t0);logs.append(log);print(args.seed,args.arm,args.objective,log,flush=True)
    final=sha(*[v.detach().numpy() for v in m.state_dict().values()]);return m,dict(initial=initial,final=final,train_hash=h.hexdigest(),train_examples=BATCH*args.steps,answer_proposals=Gnow*BATCH*args.steps,node_ticks=Gnow*BATCH*args.steps*NATIVE*TRAIN_LOOPS,pair_ticks=Gnow*BATCH*args.steps*NATIVE**2*TRAIN_LOOPS,logs=logs,seconds=time.monotonic()-t0)

@torch.no_grad()
def predict(m,x,p,T):
    m.eval();a=[]
    for i in range(0,len(x),32):a.append(m(torch.tensor(x[i:i+32]),torch.full((len(x[i:i+32]),),p),T).argmax(-1).numpy())
    return np.concatenate(a,axis=0)

def stats(pr,y):
    good=pr==y[:,None];persistent=np.logical_and.accumulate(good[:,::-1],1)[:,::-1]
    return dict(n=len(y),correct=good.sum(0).tolist(),persistent=persistent.sum(0).tolist(),ever=int(good.any(1).sum()))

def heuristics(x,y,p):
    hist=[np.bincount(row,minlength=4).argmax() for row in x];suffix=[np.bincount(row[-4:],minlength=4).argmax() for row in x]
    position=np.argmax(np.bincount([literal(row,p)[1][-1] for row in x],minlength=x.shape[1]));return dict(last=int((x[:,-1]==y).sum()),mode=int((np.array(hist)==y).sum()),suffix4mode=int((np.array(suffix)==y).sum()),onehop=sum(exact(row,1)==int(a) for row,a in zip(x,y)),best_observed_target_position=int(position),position_upperbound_diagnostic=int((x[:,position]==y).sum()))

def evaluate(m,N):
    result={};cases=[(24,p) for p in (1,2,3,4)]+[(48,p) for p in (1,2,3,4,8)]+[(96,16)]
    for n,p in cases:
        rng=np.random.default_rng(902020+n*100+p);x,y=dataset(rng,n,np.full(N,p));T=min(24,2*p+8)
        assert all(literal(a,p)[0]==int(b) for a,b in zip(x,y));pr=predict(m,x,p,T)
        a,b,ya,yb,tries=counterfactual_bank(rng,n,p,N);pa=predict(m,a,p,T);pb=predict(m,b,p,T)
        perm=rng.permutation(4);pr2=predict(m,perm[x],p,T);cf=(pa==ya[:,None])&(pb==yb[:,None]);v=dict(planted=stats(pr,y),counterfactual_both=cf.sum(0).tolist(),counterfactual_a=stats(pa,ya),counterfactual_b=stats(pb,yb),cf_attempts=tries,permutation_equivariance=(pr2==perm[pr]).sum(0).tolist(),label_hist=np.bincount(y,minlength=4).tolist(),heuristics=heuristics(x,y,p),bank_sha256=sha(x,y,a,b,ya,yb),raw=dict(x=x.tolist(),y=y.tolist(),counter_a=a.tolist(),counter_b=b.tolist(),counter_ya=ya.tolist(),counter_yb=yb.tolist(),pred=pr.tolist(),pred_a=pa.tolist(),pred_b=pb.tolist()))
        if p<=4 and n==24:
            z,zz,c=iid_bank(rng,n,p,N);v['iid']=stats(predict(m,z,p,T),zz);v['iid_attempts']=c;v['iid_sha256']=sha(z,zz)
        result[f'{n}-{p}']=v
    qual=all(result[f'24-{p}']['planted']['correct'][TRAIN_LOOPS-1]/N>=.90 and result[f'24-{p}']['counterfactual_both'][TRAIN_LOOPS-1]/N>=.80 for p in (1,2,3,4))
    return result,qual

def main():
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--arm',choices=('ordinary','noise'),required=True);p.add_argument('--objective',choices=('ce','rl'),required=True);p.add_argument('--steps',type=int,default=1600);p.add_argument('--eval-size',type=int,default=128);p.add_argument('--threads',type=int,default=1);p.add_argument('--out',required=True);a=p.parse_args();torch.set_num_threads(a.threads);torch.set_num_interop_threads(1)
    m,tr=train(a);r,qual=evaluate(m,a.eval_size);out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);torch.save(m.state_dict(),out.with_suffix('.pt'))
    data=dict(args=vars(a),train=tr,eval=r,qualified=qual,params=sum(x.numel() for x in m.parameters()),torch=torch.__version__,numpy=np.__version__);out.write_text(json.dumps(data,separators=(',',':'))+'\n');print('FINAL',a.seed,a.arm,a.objective,'qualified',qual,[(k,v['planted']['correct'][min(5,len(v['planted']['correct'])-1)]) for k,v in r.items()],flush=True)
if __name__=='__main__':main()
