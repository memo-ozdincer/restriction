"""Phase-exposure training and independent-bank schedule evaluation of frozen pointer models."""
import argparse,copy,hashlib,json,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
import base,soft_base as sb
ROOT=Path(__file__).resolve().parent
MODES=('hard','fixed','offset','iid')
SEEDS=(42,43,44)

def forward(m,x,h,sched=None,trajectory=False):
    if not isinstance(m,sb.Periodic):return m(x,h,trajectory=trajectory)
    e=m.enc(x);q=e[:,:1];rows=e[:,1:];out=[]
    for t in range(h):
        if sched is None or np.ndim(sched)==1:
            b=t%4 if sched is None else int(sched[t%len(sched)])
            q=m.blocks[b](q,torch.cat((q,rows),1))
        else:
            # Exactly one block evaluation per sample per tick, with gradients through chosen transform.
            nxt=torch.zeros_like(q)
            for b in range(4):
                idx=torch.from_numpy(np.flatnonzero(sched[t]==b))
                if len(idx):
                    z=q.index_select(0,idx);rr=rows.index_select(0,idx)
                    nxt=nxt.index_copy(0,idx,m.blocks[b](z,torch.cat((z,rr),1)))
            q=nxt
        if trajectory:out.append(m.out(m.final(q[:,0])))
    return torch.stack(out,1) if trajectory else m.out(m.final(q[:,0]))

def load_final(p):
    r=json.loads(p.read_text());m=base.Model('static')
    if r['mode']!='hard':m=sb.Periodic(m)
    m.load_state_dict(torch.load(p.with_suffix('.pt'),map_location='cpu',weights_only=True),strict=True)
    assert base.digest(m)==r['final'];return m,r

def averaged(m):
    if not isinstance(m,sb.Periodic):return m
    out=base.Model('static');d=m.state_dict();z={}
    for k in out.state_dict():
        z[k]=torch.stack([d[f'blocks.{i}.'+k[6:]] for i in range(4)]).mean(0) if k.startswith('block.') else d[k]
    out.load_state_dict(z);return out

def bank(n,h,kind,N,split):
    seed=2061200+10000*split+100*n+h+100000*int(kind=='long')
    rng=np.random.default_rng(seed);x,f,s=base.tables(rng,N,n,kind=='long');y=np.stack([base.target(f,s,j+1) for j in range(h)],1)
    assert np.array_equal(base.oracle(x,h),y[:,-1]);return x,y

def cfbank(n=16,h=11,N=512):
    rng=np.random.default_rng(2061299);x,f,s=base.tables(rng,N,n,True);z=x.copy();ff=f.copy()
    for i in range(N):
        j,k=rng.choice(n,2,replace=False)+1;z[i,[j,k],base.C:2*base.C]=z[i,[k,j],base.C:2*base.C];a,b=z[i,[j,k],:base.C].argmax(1);ff[i,[a,b]]=ff[i,[b,a]]
    y=base.target(f,s,h);yy=base.target(ff,s,h);mask=y!=yy
    assert np.array_equal(base.oracle(x,h),y) and np.array_equal(base.oracle(z,h),yy)
    return x[mask],y[mask],z[mask],yy[mask]

@torch.no_grad()
def predict(m,x,h,schedule):
    p=[];rng=np.random.default_rng(612002+h)
    for i in range(0,len(x),64):
        xx=x[i:i+64];s=rng.integers(4,size=(h,len(xx))) if isinstance(schedule,str) and schedule=='random' else schedule
        if isinstance(s,str):raise ValueError(s)
        p.append(forward(m,torch.from_numpy(xx),h,s,trajectory=True).numpy())
    return np.concatenate(p)

def score(m,x,y,sched):
    h=y.shape[1];z=predict(m,x,h,sched);p=z.argmax(-1);ok=p==y
    probs=torch.from_numpy(z[:,-1]).softmax(-1).numpy();return dict(n=len(x),correct=int(ok[:,-1].sum()),all_steps=int(ok.all(1).sum()),traj=ok.sum(0).tolist(),expected=float(probs[np.arange(len(y)),y[:,-1]].mean()),bank_sha256=hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest())

def cfscore(m,sched):
    x,y,z,yy=cfbank();a=predict(m,x,11,sched)[:,-1].argmax(-1);b=predict(m,z,11,sched)[:,-1].argmax(-1)
    return dict(n=len(y),both=int(((a==y)&(b==yy)).sum()),first=int((a==y).sum()),second=int((b==yy).sum()),bank_sha256=hashlib.sha256(x.tobytes()+y.tobytes()+z.tobytes()+yy.tobytes()).hexdigest())

def evaluate(m,diagnostics=True):
    native=[bank(8,h,'random',256,0) for h in (1,2,3,4)]
    schedules={f'rotate{i}':[(i+j)%4 for j in range(4)] for i in range(4)}|{f'single{i}':[i] for i in range(4)}
    if not isinstance(m,sb.Periodic):schedules={'rotate0':None}
    # Native-only schedule selection. No OOD outcomes are read until selected.
    val={k:[score(m,x,y,s)['correct'] for x,y in native] for k,s in schedules.items()}
    selected=max(val,key=lambda k:sum(val[k]));best_single=max([k for k in val if k.startswith('single')],key=lambda k:sum(val[k]),default='rotate0')
    sel_rot=max([k for k in val if k.startswith('rotate')],key=lambda k:sum(val[k]))
    models={k:(m,s) for k,s in schedules.items()}
    if diagnostics and isinstance(m,sb.Periodic):models|={'random':(m,'random'),'averaged':(averaged(m),None),'cutover4':(m,[0,1,2,3]+[3]*27),'cutover1':(m,[0]+[3]*30)}
    banks={f'{n}-{h}-{kind}':bank(n,h,kind,512,1) for n,h,kind in ((8,1,'random'),(8,2,'random'),(8,3,'random'),(8,4,'random'),(16,7,'long'),(16,11,'long'),(16,15,'long'),(16,11,'random'))}
    e={}
    for k,(mm,s) in models.items():
        e[k]={kk:score(mm,x,y,s) for kk,(x,y) in banks.items()};e[k]['counterfactual']=cfscore(mm,s)
    return dict(native_selection=val,selected=selected,selected_single=best_single,selected_rotation=sel_rot,eval=e)

def train(a):
    tm=time.time();m,opt,dr,ar,pr,rec=sb.load(a.seed,'hard' if a.mode=='hard' else 'free');sr=np.random.default_rng(20261202+a.seed);cnt=base.counters();schedhash=hashlib.sha256();counts=np.zeros((4,4),int);start=base.digest(m,opt)
    for i in range(600):
        h=int(dr.integers(1,5));x,f,s=base.tables(dr,base.BATCH,8);y=base.target(f,s,h)
        if i%200==0:assert np.array_equal(base.oracle(x,h),y)
        cnt['data_digest'].update(x.tobytes()+y.tobytes()+bytes([h]));x=np.repeat(x,base.G,0);y=np.repeat(y,base.G);n=len(x)
        eps=.25*torch.randn(h,n,1,m.d,generator=pr);cnt['noise_digest'].update(eps.numpy().tobytes())
        offs=sr.integers(4,size=n);iid=sr.integers(4,size=(h,n));schedhash.update(offs.tobytes()+iid.tobytes())
        sched=(np.arange(h)[:,None]+offs[None,:])%4 if a.mode=='offset' else iid if a.mode=='iid' else None
        eff=np.broadcast_to(np.arange(h)[:,None]%4,(h,n)) if sched is None else sched
        for t in range(h):counts[t]+=np.bincount(eff[t],minlength=4)
        z=forward(m,torch.from_numpy(x),h,sched);pp=z.detach().softmax(-1).numpy();u=ar.random(n);cnt['action_digest'].update(u.tobytes());act=np.minimum((u[:,None]>np.cumsum(pp,axis=1)).sum(1),base.C-1)
        scores=(act==y).astype('f').reshape(base.BATCH,base.G);adv=(scores-scores.mean(1,keepdims=True)).reshape(-1)
        loss=F.cross_entropy(z,torch.from_numpy(y)) if a.objective=='ce' else (F.cross_entropy(z,torch.from_numpy(act),reduction='none')*torch.from_numpy(adv)).mean()
        opt.zero_grad();loss.backward();norm=nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step()
        cnt['updates']+=1;cnt['attempts']+=n;cnt['wins']+=int(scores.sum());cnt['mixed']+=int(((scores.sum(1)>0)&(scores.sum(1)<base.G)).sum());cnt['nonzero_grad']+=int(norm>1e-10);cnt['node_ticks']+=n*h;cnt['attention_pair_ticks']+=n*h*9
    p=Path(a.out);torch.save(m.state_dict(),p.with_suffix('.pt'));r=dict(seed=a.seed,mode=a.mode,objective=a.objective,source_fork=rec['fork'],start=start,final=base.digest(m),params=sum(p.numel() for p in m.parameters()),counts=base.seal(cnt),schedule_hash=schedhash.hexdigest(),phase_counts=counts.tolist(),similarity=sb.similarities(m),time_train=time.time()-tm,torch=torch.__version__,**evaluate(m));base.save_json(p,r);print(a.mode,a.objective,a.seed,r['eval']['rotate0']['16-15-long']['correct'],flush=True)

def frozen(a):
    m,r=load_final(Path(a.source));tm=time.time();out=dict(source=Path(a.source).name,seed=r['seed'],objective=r['objective'],mode=r['mode'],weights_hash=r['final'],params=r['params'],**evaluate(m),seconds=time.time()-tm);base.save_json(Path(a.out),out)

def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=('train','frozen'));p.add_argument('--seed',type=int);p.add_argument('--objective',choices=('ce','rl'));p.add_argument('--mode',choices=MODES);p.add_argument('--source');p.add_argument('--out',required=True);a=p.parse_args();torch.set_num_threads(1);torch.set_num_interop_threads(1);(train if a.phase=='train' else frozen)(a)
if __name__=='__main__':main()
