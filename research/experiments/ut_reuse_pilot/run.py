import argparse, copy, hashlib, json, time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

PERM=np.array([[1,0,2],[0,2,1]],dtype=np.int64)
MODES=('fixed','noise','horizon','both')

def oracle(x):
    z=x[:,0].copy()
    for j in range(1,x.shape[1]): z=PERM[x[:,j]-3,z]
    return z

def verify(x,y):
    for tokens,tgt in zip(x,y):
        z=int(tokens[0]);p=[0,1,2]
        for k in tokens[1:]:
            a,b=(0,1) if k==3 else (1,2)
            p=[b if q==a else a if q==b else q for q in p]
        assert p[z]==tgt

def tasks(rng,n,w):
    x=np.empty((n,w+1),dtype=np.int64)
    x[:,0]=rng.integers(3,size=n);x[:,1:]=rng.integers(3,5,size=(n,w))
    y=oracle(x);verify(x,y);return x,y

def exhaustive(w):
    x=np.array([[s]+[3+((i>>j)&1) for j in range(w)] for s in range(3) for i in range(2**w)])
    y=oracle(x);verify(x,y);return x,y

def order_pairs(w,n,seed):
    rng=np.random.default_rng(seed);a=[];b=[]
    while len(a)<n:
        x,y=tasks(rng,1,w);z=x.copy();rng.shuffle(z[0,1:]);yz=oracle(z)
        if y[0]!=yz[0]: a.append(x[0]);b.append(z[0])
    a=np.array(a);b=np.array(b);assert np.array_equal(np.sort(a[:,1:],1),np.sort(b[:,1:],1));assert np.all(oracle(a)!=oracle(b));return a,b

class Processor(nn.Module):
    def __init__(self,H=16,heads=2):
        super().__init__();self.H=H;self.heads=heads
        self.norm1=nn.LayerNorm(H);self.norm2=nn.LayerNorm(H);self.norm3=nn.LayerNorm(H)
        self.qkv=nn.Linear(H,3*H);self.proj=nn.Linear(H,H)
        self.ff=nn.Sequential(nn.Linear(H,2*H),nn.GELU(),nn.Linear(2*H,H))
        self.relative=nn.Parameter(torch.zeros(heads,17))
    def forward(self,h,x,bias_index):
        B,N,H=h.shape
        z=self.norm1(h+x)
        q,k,v=self.qkv(z).reshape(B,N,3,self.heads,H//self.heads).permute(2,0,3,1,4)
        att=F.scaled_dot_product_attention(q,k,v,attn_mask=self.relative[:,bias_index][None],dropout_p=0.)
        h=h+self.proj(att.transpose(1,2).reshape(B,N,H))
        return self.norm3(h+self.ff(self.norm2(h)))

class Model(nn.Module):
    def __init__(self):
        super().__init__();self.enc=nn.Embedding(5,16);self.block=Processor();self.out=nn.Linear(16,3)
    def forward(self,x,ticks,noise=None,trace=False):
        e=self.enc(x);h=e
        i=torch.arange(x.shape[1],device=x.device);idx=(i[None,:]-i[:,None]).clamp(-8,8)+8
        history=[]
        for t in range(ticks):
            h=self.block(h,e,idx)
            if noise is not None:h=h+noise[t]
            if trace: history.append(self.out(h[:,-1]))
        return self.out(h[:,-1]) if not trace else torch.stack(history)

def digest(m,opt):
    h=hashlib.sha256()
    for p in m.state_dict().values():h.update(p.detach().numpy().tobytes())
    for s in opt.state.values():
        for k in sorted(s):h.update(s[k].detach().numpy().tobytes())
    return h.hexdigest()

def bankhash(x,y):return hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest()

def trace_probs(m,x,T,chunk=24):
    with torch.no_grad():
        u=[F.softmax(m(torch.from_numpy(x[j:j+chunk]),T,trace=True),-1).numpy() for j in range(0,len(x),chunk)]
    return np.concatenate(u,axis=1)

def score(p,y):
    return dict(n=len(y),greedy=int((p.argmax(-1)==y).sum()),expected=float(p[np.arange(len(y)),y].mean()))

def native(m):
    cells={};allg=alln=0;mean=0
    for w in range(1,5):
        x,y=exhaustive(w);z=score(trace_probs(m,x,6)[-1],y);cells[str(w)]=z;allg+=z['greedy'];alln+=z['n'];mean+=z['expected']*z['n']
    return dict(cells=cells,greedy=allg,n=alln,expected=mean/alln,qualified=(cells['1']['greedy']==6 and mean/alln>=.95))

def evaluate(m):
    R={'native':native(m),'lengths':{},'compose':{}}
    for w in (6,8,16,32):
        x,y=tasks(np.random.default_rng(57600+w),96,w);a,b=order_pairs(w,96,57700+w)
        ya=oracle(a);yb=oracle(b);p=trace_probs(m,x,4*w);pa=trace_probs(m,a,4*w);pb=trace_probs(m,b,4*w)
        g=p.argmax(-1)==y[None,:]
        cells={}
        for T in (6,2*w,4*w):
            j=T-1;both=(pa[j].argmax(-1)==ya)&(pb[j].argmax(-1)==yb)
            cells[str(T)]={**score(p[j],y),'pair_both_correct':int(both.sum()),'pair_n':len(ya)}
        R['lengths'][str(w)]={'sample_hash':bankhash(x,y),'pair_hash':bankhash(np.concatenate([a,b]),np.concatenate([ya,yb])),'ticks':cells,'early_correct_then_wrong':int((g[2*w-1]&~g[4*w-1]).sum()),'early_correct':int(g[2*w-1].sum()),'ever_correct':int(g.any(0).sum())}
    for w in (3,4,8):
        x,y=tasks(np.random.default_rng(57800+w),96,2*w);u=x[:,:w+1];uy=oracle(u);v=np.column_stack([uy,x[:,w+1:]])
        assert np.array_equal(oracle(v),y)
        pu=trace_probs(m,u,max(6,2*w))[-1];pv=trace_probs(m,v,max(6,2*w))[-1];pz=trace_probs(m,x,4*w)[-1]
        ok=(pu.argmax(-1)==uy)&(pv.argmax(-1)==y);joint=(pz.argmax(-1)==y)
        R['compose'][str(w)]={'n':len(y),'both_parts_correct':int(ok.sum()),'joint_correct':int(joint.sum()),'joint_and_parts_correct':int((joint&ok).sum()),'both_parts_expected':float((pu[np.arange(len(y)),uy]*pv[np.arange(len(y)),y]).mean()),'joint_expected':score(pz,y)['expected'],'bank_hash':bankhash(x,y)}
    return R

def make(seed):
    torch.manual_seed(seed);m=Model();opt=torch.optim.Adam(m.parameters(),lr=.003)
    rngs=[np.random.default_rng(seed+k) for k in (10000,20000,40000)]
    pr=torch.Generator().manual_seed(seed+30000)
    return m,opt,*rngs,pr

def counts():return dict(updates=0,attempts=0,wins=0,mixed=0,node_ticks=0,attention_pair_ticks=0,loop_updates=0)

def step(m,opt,tr,ar,pr,counts,hashes,T,maxwidth,noise,objective,width_override=None):
    w=int(tr.integers(1,maxwidth+1)) if width_override is None else width_override;x,y=tasks(tr,24,w);hashes[0].update(x.tobytes());hashes[0].update(y.tobytes())
    x=np.repeat(x,8,axis=0);y=np.repeat(y,8);u=ar.random(len(x));hashes[1].update(u.tobytes())
    eps=.3*torch.randn((8,len(x),w+1,16),generator=pr)
    logits=m(torch.from_numpy(x),T,eps[:T] if noise else None)
    p=F.softmax(logits.detach(),-1).numpy()
    act=np.clip((u[:,None]>np.cumsum(p,axis=-1)).sum(-1),0,2)
    r=(act==y).astype('f').reshape(-1,8);adv=(r-r.mean(1,keepdims=True)).reshape(-1)
    if objective=='ce':loss=F.cross_entropy(logits,torch.from_numpy(y))
    else:loss=(F.cross_entropy(logits,torch.from_numpy(act),reduction='none')*torch.from_numpy(adv)).mean()
    opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step()
    counts['updates']+=1;counts['attempts']+=len(x);counts['wins']+=int(r.sum());counts['mixed']+=int(((r.sum(1)>0)&(r.sum(1)<8)).sum());counts['node_ticks']+=len(x)*(w+1)*T;counts['attention_pair_ticks']+=len(x)*(w+1)**2*T;counts['loop_updates']+=T

def payload(m):return {k:z.detach().numpy().tolist() for k,z in m.state_dict().items()}

def main(a):
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    start=time.time();m,opt,tr,ar,hr,pr=make(a.seed);initial=digest(m,opt);cnt=counts();hashes=[hashlib.sha256(),hashlib.sha256()]
    for i in range(1,a.prefix+1):
        maxwidth=min(4,1+(i-1)//300)
        step(m,opt,tr,ar,pr,cnt,hashes,6,maxwidth,False,a.objective)
        if i%300==0: print(a.seed,a.objective,i,native(m),flush=True)
    fork=digest(m,opt);base=native(m)
    R=dict(seed=a.seed,objective=a.objective,params=sum(z.numel() for z in m.parameters()),initial=initial,fork=fork,qualification=base,prefix_counts=cnt,prefix_hashes=[x.hexdigest() for x in hashes],prefix_weights=payload(m),torch=torch.__version__,arms={})
    if base['qualified']:
        R['frozen']=evaluate(m)
        # Reuse identical source checkpoint and stream states in every arm.
        state=(copy.deepcopy(m.state_dict()),copy.deepcopy(opt.state_dict()),*[copy.deepcopy(r.bit_generator.state) for r in (tr,ar,hr)],pr.get_state().clone())
        for mode in MODES:
            m,opt,tr,ar,hr,pr=make(a.seed);m.load_state_dict(state[0]);opt.load_state_dict(copy.deepcopy(state[1]));assert digest(m,opt)==fork
            for r,s in zip((tr,ar,hr),state[2:5]):r.bit_generator.state=copy.deepcopy(s)
            pr.set_state(state[5]);cnt=counts();hashes=[hashlib.sha256(),hashlib.sha256()]
            for i in range(a.suffix):
                if i%2==0:
                    order=(4,8) if hr.integers(2)==0 else (8,4)
                    w=int(tr.integers(1,5))
                T=order[i%2] if mode in ('horizon','both') else 6
                step(m,opt,tr,ar,pr,cnt,hashes,T,4,mode in ('noise','both'),'rl',w)
            R['arms'][mode]=dict(fork=fork,counts=cnt,hashes=[x.hexdigest() for x in hashes],eval=evaluate(m),weights=payload(m))
            print(a.seed,a.objective,mode,R['arms'][mode]['eval']['native'],R['arms'][mode]['eval']['lengths']['16']['ticks']['32'],flush=True)
            Path(a.out).write_text(json.dumps(R,separators=(',',':'))+'\n')
    R['seconds']=time.time()-start;Path(a.out).write_text(json.dumps(R,separators=(',',':'))+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--objective',choices=('rl','ce'),default='rl');p.add_argument('--prefix',type=int,default=1800);p.add_argument('--suffix',type=int,default=800);p.add_argument('--out',required=True);main(p.parse_args())
