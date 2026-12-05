import os,sys,time,hashlib,json,itertools
from pathlib import Path
import torch, numpy as np
from torch import nn
torch.set_num_threads(1); torch.set_num_interop_threads(1)

# Shared standard post-LN Transformer layer, causal radius-one finite attention.
class Block(nn.Module):
    def __init__(self,H):
        super().__init__();self.qkv=nn.Linear(H,H*3); self.proj=nn.Linear(H,H); self.norm1=nn.LayerNorm(H); self.ff1=nn.Linear(H,2*H); self.ff2=nn.Linear(2*H,H);self.norm2=nn.LayerNorm(H)
    def forward(self,h):
        B,N,H=h.shape
        q,k,v=self.qkv(h).reshape(B,N,3,H).unbind(2)
        # Standard scaled-dot-product attention, containing self and previous token only.
        score=(q*k).sum(-1)/H**.5; prior=(q*torch.roll(k,1,1)).sum(-1)/H**.5
        alpha=torch.sigmoid(prior-score); alpha=torch.cat((torch.zeros_like(alpha[:,:1]),alpha[:,1:]),1)
        att=v+alpha[...,None]*(torch.roll(v,1,1)-v)
        h=self.norm1(h+self.proj(att))
        return self.norm2(h+self.ff2(torch.relu(self.ff1(h))))
class Model(nn.Module):
    def __init__(self,H):
        super().__init__();self.enc=nn.Linear(2,H);self.block=Block(H);self.out=nn.Linear(H,1)
    def inputs(self,b):
        return b
    def forward(self,b,T,trace=False):
        x=self.enc(self.inputs(b)); h=x; hs=[]
        for t in range(T):
            h=self.block(h+x)
            if trace:hs.append(h)
        return (self.out(h).squeeze(-1),torch.stack(hs)) if trace else self.out(h).squeeze(-1)

import argparse
def simulate(m,b,T,cut=0,trace=False):
    x=m.enc(m.inputs(b)); h=x
    states=[]
    if cut:
        with torch.no_grad():
            for _ in range(cut): h=m.block(h+x)
        h=h.detach()
    for t in range(cut,T):
        h=m.block(h+x)
        if trace: states.append(h)
    return m.out(h).squeeze(-1),states

def target(obs):
    b,r=obs[:,:,0].astype(int),obs[:,:,1].astype(int)
    y=np.zeros_like(b)
    for j in range(b.shape[1]):
        y[:,j]=b[:,j] ^ (y[:,j-1] * (1-r[:,j]) if j else 0)
    return y.astype('f')
def evalbank(m,device,maxwidth=128):
    results={};errors={};traces={}
    with torch.inference_mode():
        for w in range(2,maxwidth+1):
            rng=np.random.default_rng(50100+w)
            for kind in ('pure','mixed'):
                if kind=='pure':
                    b=np.array(list(itertools.product([0,1],repeat=w)),dtype=np.float32) if w<=8 else rng.integers(0,2,(128,w)).astype('f')
                    r=np.zeros_like(b)
                elif w<=5:
                    br=np.array(list(itertools.product([0,1],repeat=2*w-1)),dtype=np.float32)
                    b=br[:,:w];r=np.column_stack([np.ones(len(br),dtype=np.float32),br[:,w:]])
                else:
                    b=rng.integers(0,2,(128,w)).astype('f');r=rng.integers(0,2,(128,w)).astype('f')
                r[:,0]=1
                obs=np.stack([b,r],-1);y=target(obs).astype(bool);obs=torch.tensor(obs,device=device)
                x=m.enc(obs);h=x
                for t in range(1,4*w+9):
                    prev=h;h=m.block(h+x)
                    if t in (2*w+8,4*w+8):
                        logits=m.out(h).squeeze(-1).cpu().numpy();er=(logits>0)!=y
                        key=f'{w}:{t}:{kind}'
                        results[key]={'n':len(b),'correct':int((~er.any(1)).sum()),'bit':float((~er).mean()),'min_margin':float((logits*(2*y.astype(int)-1)).min()),'max_residual':float((h-prev).abs().max())}
                        errors[key]=np.where(er.any(1),er.argmax(1),-1).tolist()
                        if w in (5,8,16,32,64,128):traces[key]={'bits':b.astype(int).tolist(),'reset':r.astype(int).tolist(),'logits':logits.tolist(),'residual':(h-prev).abs().amax(-1).cpu().tolist()}
    return results,errors,traces
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--width',type=int,required=True);ap.add_argument('--mode',choices=['ordinary','progressive'],required=True)
    ap.add_argument('--seed',type=int,default=42);ap.add_argument('--budget',type=int,default=6000*64*5*16*3)
    ap.add_argument('--device',default='cuda');ap.add_argument('--maxwidth',type=int,default=128)
    a=ap.parse_args();torch.manual_seed(a.seed);rng=np.random.default_rng(a.seed+10000);cutrng=np.random.default_rng(a.seed+999);resetrng=np.random.default_rng(a.seed+1240)
    torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
    m=Model(a.width).to(a.device); opt=torch.optim.AdamW(m.parameters(),lr=.003)
    initial=hashlib.sha256(b''.join(p.detach().cpu().numpy().tobytes() for p in m.parameters())).hexdigest()
    used=0;n=0;metrics=[];start=time.monotonic()
    while True:
        w=int(rng.integers(2,9));T=int(rng.integers(w,3*w+5))
        cut=int(cutrng.integers(T)) if a.mode=='progressive' else 0
        cost=64*w*(T+2*(T-cut))
        if used+cost>a.budget:break
        b=rng.integers(0,2,(64,w)).astype('f'); r=(resetrng.random((64,w))<resetrng.choice([0,.25,.5])).astype('f');r[:,0]=1;obs=np.stack([b,r],-1);y=torch.tensor(target(obs),device=a.device);b=torch.tensor(obs,device=a.device)
        z,_=simulate(m,b,T,cut); loss=nn.functional.binary_cross_entropy_with_logits(z,y)
        opt.zero_grad(set_to_none=True);loss.backward();g=nn.utils.clip_grad_norm_(m.parameters(),1.)
        assert torch.isfinite(loss) and torch.isfinite(g)
        opt.step();n+=1;used+=cost
        if n%250==0 or n==1:
            r={'update':n,'work':used,'loss':float(loss.detach()),'exact':float(((z>0)==(y>0)).all(1).float().mean()),'grad':float(g),'seconds':time.monotonic()-start};metrics.append(r);print(r,flush=True)
    if a.device.startswith('cuda'):torch.cuda.synchronize()
    elapsed=time.monotonic()-start
    prefix=f'reset-{a.mode}-h{a.width}-s{a.seed}'
    weights={k:v.detach().cpu().numpy().tolist() for k,v in m.state_dict().items()}
    out={'mode':a.mode,'H':a.width,'seed':a.seed,'work':used,'budget':a.budget,'updates':n,'seconds':elapsed,'initial':initial,'torch':torch.__version__,'device':a.device,'params':sum(p.numel() for p in m.parameters()),'metrics':metrics,'weights':weights}
    Path(prefix+'.json').write_text(json.dumps(out,indent=2))
    results,errors,traces=evalbank(m,a.device,a.maxwidth);out['eval']=results
    out['qualifies']=all(v['correct']==v['n'] for k,v in results.items() if int(k.split(':')[0])>=5)
    Path(prefix+'.json').write_text(json.dumps(out,indent=2))
    import gzip
    with gzip.open(prefix+'.trajectories.json.gz','wt') as f:json.dump({'first_errors':errors,'selected_traces':traces},f)
    print('RESULT',prefix,'qualifies',out['qualifies'],{k:v for k,v in results.items() if int(k.split(':')[0]) in (5,8,16,32,64,128)},flush=True)
if __name__=='__main__':main()
