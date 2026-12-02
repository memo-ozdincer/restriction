import argparse,hashlib,json,time,types
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from models import GeneralTransformerModel
from generate_training_data import generate_prompt_matrix_parity
from utils import convert_to_one_hot,exact_match_accuracy
from curriculum import Curriculum

STEPS=4000;BATCH=16;INTERVAL=100;WIDTH=64;HEADS=16;SIGMA=.3

def model():
    return GeneralTransformerModel(6,128,n_embd=WIDTH,n_layer=1,n_head=HEADS,linear_embedding=True)

def noisy_forward(m,x,T,eps):
    e=m._read_in(x);h=torch.zeros_like(e);result=[]
    for i in range(T):
        if i>0 and eps is not None:h=h+eps[i-1]
        h=m.forward_single(h+e)
        result.append(m._read_out(h).clone())
    return result

def verify(xs,ns,ys,mask):
    for x,n,y,z in zip(xs,ns.flatten(),ys,mask):
        k=int(n)
        assert int(x[k])==2 and torch.all((x[:k]==0)|(x[:k]==1))
        assert int(y[k])==sum(int(v) for v in x[:k])%2
        assert torch.all(y[k+1:]==3) and torch.all(z[:k]==0) and torch.all(z[k:]==1)

def digest(m):
    z=hashlib.sha256()
    for p in m.state_dict().values():z.update(p.detach().cpu().numpy().tobytes())
    return z.hexdigest()

def ev(m,n,N,seed,full=True):
    old=np.random.get_state();np.random.seed(seed)
    xs,ns,y,z=generate_prompt_matrix_parity(N,min_num_digits=n,max_num_digits=n+1,max_len=n+2)
    np.random.set_state(old);verify(xs,ns,y,z)
    x=torch.tensor(convert_to_one_hot(xs));H=n+20 if full else n+2;cells=[]
    with torch.no_grad():
        p=torch.cat([torch.stack(m.looped_forward(x[i:i+16],H)) for i in range(0,N,16)],1)
        for j in range(H):
            r=p[j].argmax(-1)
            g=exact_match_accuracy(r[z==1].reshape(N,-1),y[z==1].reshape(N,-1))
            c=F.cross_entropy(p[j][z==1],r[z==1]).item()
            pg=(r[:,n]==y[:,n]).sum().item()
            pad=(r[:,n+1:]==3).all(-1).sum().item()
            cells.append(dict(tick=j+1,greedy=int(round(g*N)),n=N,parity_greedy=pg,pads_greedy=pad,confidence_ce=c))
    best=min(range(H),key=lambda j:cells[j]['confidence_ce'])
    oracle=max(range(H),key=lambda j:cells[j]['greedy'])
    h=hashlib.sha256()
    for v in (xs,ns,y,z):h.update(v.numpy().tobytes())
    return dict(length=n,bank_hash=h.hexdigest(),fixed=cells[n-1],adaptive=cells[best],oracle_best=cells[oracle],curve=cells)

def main(a):
    torch.set_num_threads(4);torch.set_num_interop_threads(1);t0=time.time()
    torch.manual_seed(a.seed);np.random.seed(a.seed+10000);nrng=torch.Generator().manual_seed(a.seed+20000)
    m=model();m.train();h0=digest(m);opt=torch.optim.AdamW(m.parameters(),lr=1e-4)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,STEPS-21*INTERVAL,eta_min=0.0)
    curr=Curriculum(types.SimpleNamespace(points=types.SimpleNamespace(start=2,end=21,inc=1,interval=INTERVAL)))
    cnt=dict(examples=0,node_ticks=0,attention_pair_ticks=0,masked_targets=0,updates=0);task_hash=hashlib.sha256();hist=[]
    for i in range(STEPS):
        n=curr.n_points
        xs,ns,ys,mask=generate_prompt_matrix_parity(BATCH,min_num_digits=1,max_num_digits=n,max_len=n+1)
        verify(xs,ns,ys,mask)
        for v in (xs,ns,ys,mask):task_hash.update(v.numpy().tobytes())
        x=torch.tensor(convert_to_one_hot(xs));T=n+2
        eps=torch.randn((T-1,*x.shape[:2],WIDTH),generator=nrng)*SIGMA
        opt.zero_grad()
        out=noisy_forward(m,x,T,eps) if a.condition=='noise' else m.looped_forward(x,T)
        z=torch.stack([out[ns[t].item()-1][t] for t in range(BATCH)])
        loss=F.cross_entropy(z[mask==1],ys[mask==1]);loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.0);opt.step()
        if i>21*INTERVAL:sched.step()
        cnt['updates']+=1;cnt['examples']+=BATCH;cnt['node_ticks']+=BATCH*(n+1)*T;cnt['attention_pair_ticks']+=BATCH*(n+1)**2*T;cnt['masked_targets']+=int(mask.sum())
        curr.update()
        if (i+1)%1000==0:
            z=dict(update=i+1,loss=float(loss.detach()),native=ev(m,curr.n_points-1,64,90100+curr.n_points,False),seconds=time.time()-t0)
            hist.append(z);print(a.seed,a.condition,i+1,z['native']['fixed'],flush=True)
    E={str(n):ev(m,n,128,92800+n) for n in (20,24,30,40,50,64)}
    # Store only parameters used by the official no-position loop, separately
    # from unused randomly initialized vocabulary and positional tables.
    active={name:v.detach().tolist() for name,v in m.named_parameters() if v.grad is not None}
    total=sum(v.numel() for v in m.parameters());used=sum(v.numel() for v in m.parameters() if v.grad is not None)
    R=dict(seed=a.seed,condition=a.condition,initial_hash=h0,total_parameters=total,active_parameters=used,counts=cnt,task_hash=task_hash.hexdigest(),history=hist,eval=E,qualified=E['20']['fixed']['greedy']/128>=.95,config=dict(steps=STEPS,batch=BATCH,interval=INTERVAL,hidden=WIDTH,heads=HEADS,sigma=SIGMA),weights=active,seconds=time.time()-t0)
    Path(a.out).write_text(json.dumps(R,separators=(',',':'))+'\n')
    print(a.seed,a.condition,'final',[(n,z['fixed']['greedy'],z['adaptive']['greedy']) for n,z in E.items()],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--condition',choices=('ordinary','noise'),required=True);p.add_argument('--out',required=True);main(p.parse_args())
