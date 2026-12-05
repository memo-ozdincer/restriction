import os,sys,time,hashlib,json,itertools
from pathlib import Path
import torch, numpy as np
from torch import nn
torch.set_num_threads(1); torch.set_num_interop_threads(1)
H=int(sys.argv[1]); dose=float(sys.argv[2]); seed=42; torch.manual_seed(seed); rng=np.random.default_rng(seed+10000)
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
        return torch.stack((b,torch.cat((torch.ones_like(b[:,:1]),torch.zeros_like(b[:,1:])),1)),dim=-1)
    def forward(self,b,T,trace=False):
        x=self.enc(self.inputs(b)); h=x; hs=[]
        for t in range(T):
            h=self.block(h+x)
            if self.training and dose: h=h+dose*torch.randn_like(h)
            if trace:hs.append(h)
        return (self.out(h).squeeze(-1),torch.stack(hs)) if trace else self.out(h).squeeze(-1)
def batch(N,w,allwords=False):
    b=np.array(list(itertools.product([0.,1.],repeat=w)),dtype=np.float32) if allwords else rng.integers(0,2,(N,w)).astype('f')
    y=np.cumsum(b,axis=1)%2
    return torch.from_numpy(b),torch.from_numpy(y)
def eval(m,N,w,T,allwords=False):
    b,y=batch(N,w,allwords)
    with torch.no_grad():
        z,hs=m(b,T,True)
    return {'n':len(b),'correct':int(((z>0)==y).all(1).sum()),'bit':float(((z>0)==y).float().mean()),'min_margin':float((z*(2*y-1)).min()),'max_final_residual':float((hs[-1]-hs[-2]).abs().max())}
def panel():
    r=np.random.default_rng(81020261205)
    stress=np.array([[0]*16,[1]*16,[0,1]*8,[1,0]*8,[1]+[0]*15,[0]*15+[1],[0]*8+[1]*8,[1]*8+[0]*8],dtype=np.float32)
    return np.concatenate([stress,r.integers(0,2,(128,16)).astype('f')])
def evaluate_panel(m):
    m.eval()
    res={}
    with torch.no_grad():
        for w,bs in [(8,np.array(list(itertools.product([0.,1.],repeat=8)),dtype=np.float32)),(16,panel())]:
            b=torch.from_numpy(bs)
            y=np.cumsum(bs,axis=1)%2
            h=m.enc(m.inputs(b)); x=h
            for t in range(1,257):
                h=m.block(h+x)
                if t in ((64,128) if w==8 else (64,128,256)):
                    z=m.out(h).squeeze(-1).numpy()
                    margin=z*(2*y-1)
                    res[f'{w}:{t}']={'n':len(bs),'correct':int((margin>0).all(1).sum()),'min_margin':float(margin.min())}
                if w==8 and t==128:break
    m.train();return res
def main():
    m=Model(H); opt=torch.optim.AdamW(m.parameters(),lr=.003);start=time.time()
    nupdates=12000; samples=0; token_ticks=0; metrics={}
    # Separate generator for training data and model RNG, both pinned.
    for i in range(nupdates):
        w=int(rng.integers(2,9));T=int(rng.integers(8,2*w+17));b,y=batch(64,w);z=m(b,T)
        loss=nn.functional.binary_cross_entropy_with_logits(z,y)
        opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step();samples+=len(b);token_ticks+=len(b)*w*T
        if (i+1)%1000==0:print(i+1,float(loss),flush=True)
        if i+1 in (2000,6000,12000):
            result=evaluate_panel(m);metrics[str(i+1)]=result;print(i+1,result,flush=True)
            checkpoint={'H':H,'dose':dose,'seed':seed,'updates':i+1,'params':sum(p.numel() for p in m.parameters()),'samples':samples,'node_ticks':token_ticks,'seconds':time.time()-start,'eval':result,'weights':{k:v.detach().numpy().tolist() for k,v in m.state_dict().items()},'metrics':metrics}
            Path(f'model-{H}-{dose}-{i+1}.json').write_text(json.dumps(checkpoint,indent=2))
            if all(q['correct']==q['n'] for q in result.values()): break
if __name__=='__main__':main()
