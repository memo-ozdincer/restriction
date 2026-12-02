"""Matched periodic-vs-soft weight sharing on previously qualified pointer policies."""
import argparse,copy,hashlib,json,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
import base

ROOT=Path(__file__).resolve().parent
PARAMS=('q.weight','k.weight','v.weight','proj.weight','ff.0.weight','ff.2.weight')
MODES={'hard':None,'free':0.0,'soft01':0.1,'soft10':10.0}

class Periodic(nn.Module):
    def __init__(self,m):
        super().__init__();self.arch='static';self.d=m.d
        self.enc=copy.deepcopy(m.enc)
        self.blocks=nn.ModuleList([copy.deepcopy(m.block) for _ in range(4)])
        self.final=copy.deepcopy(m.final);self.out=copy.deepcopy(m.out)
    def forward(self,x,hops,noise=None,trajectory=False):
        e=self.enc(x);q=e[:,:1];rows=e[:,1:];out=[]
        for t in range(hops):
            q=self.blocks[t%4](q,torch.cat((q,rows),1))
            if noise is not None:q=q+noise[t]
            if trajectory:out.append(self.out(self.final(q[:,0])))
        return torch.stack(out,1) if trajectory else self.out(self.final(q[:,0]))

def mapname(k):
    return 'block.'+k.split('.',2)[2] if k.startswith('blocks.') else k

def clone_optimizer(m,opt,new):
    # Source optimizer has exactly one parameter group; preserve all hyperparameters.
    assert len(opt.param_groups)==1
    cfg={k:v for k,v in opt.param_groups[0].items() if k!='params'}
    no=torch.optim.Adam(new.parameters(),**cfg)
    old=dict(m.named_parameters())
    for k,p in new.named_parameters():no.state[p]=copy.deepcopy(opt.state[old[mapname(k)]])
    return no

def load(seed,mode):
    path=ROOT/'inputs'/f'prefix-static-{seed}-ce.json';rec=json.loads(path.read_text())
    assert rec['qualified'] and rec['arch']=='static' and rec['source']=='ce'
    # Trusted experiment-authored checkpoint, previously archived in project; SHA
    # manifests verified externally before use. Contains NumPy RNG state.
    ck=torch.load(path.with_suffix('.pt'),map_location='cpu',weights_only=False)
    m=base.Model('static');m.load_state_dict(ck['model']);opt=torch.optim.Adam(m.parameters(),lr=.003);opt.load_state_dict(ck['opt'])
    assert base.digest(m,opt)==rec['fork']==ck['fork']
    dr,ar,pr=base.train_rng(seed);dr.bit_generator.state=ck['dr'];ar.bit_generator.state=ck['ar'];pr.set_state(ck['pr'])
    if mode!='hard':
        n=Periodic(m);no=clone_optimizer(m,opt,n)
        ww=dict(m.named_parameters());nw=dict(n.named_parameters());assert all(torch.equal(ww[mapname(k)],v) for k,v in nw.items())
        for k,p in nw.items():
            st=opt.state[ww[mapname(k)]];newst=no.state[p]
            for j,v in st.items():assert torch.equal(v,newst[j]) and v.data_ptr()!=newst[j].data_ptr()
        with torch.no_grad():
            x,*_=base.bank(8,4,N=8);x=torch.from_numpy(x)
            # Same weights and operation order: equality should be bitwise.
            for h in (1,4,8):assert torch.equal(m(x,h,trajectory=True),n(x,h,trajectory=True))
        m,opt=n,no
    return m,opt,dr,ar,pr,rec

def penalty(m):
    assert isinstance(m,Periodic)
    ds=[dict(b.named_parameters()) for b in m.blocks]
    return torch.stack([1-F.cosine_similarity(ds[i][k].flatten(),ds[i+1][k].flatten(),dim=0) for i in range(3) for k in PARAMS]).mean()

@torch.no_grad()
def similarities(m):
    if not isinstance(m,Periodic):return dict(adjacent_mean=1.0,all_pair_mean=1.0,adjacent_min=1.0,all_pairs={})
    ds=[dict(b.named_parameters()) for b in m.blocks];out={};adj=[];allx=[]
    for i in range(4):
        for j in range(i+1,4):
            d={k:float(F.cosine_similarity(ds[i][k].flatten(),ds[j][k].flatten(),dim=0)) for k in PARAMS};out[f'{i}-{j}']=d;allx.extend(d.values())
            if j==i+1:adj.extend(d.values())
    return dict(adjacent_mean=float(np.mean(adj)),all_pair_mean=float(np.mean(allx)),adjacent_min=min(adj),all_pairs=out)

def update(m,opt,objective,h,dr,ar,pr,cnt,lam):
    # Same task, action sampling, objective and optimizer as base.update;
    # only add cosine penalty (and track additional overhead).
    x,f,s=base.tables(dr,base.BATCH,8);y=base.target(f,s,h)
    if cnt['updates']%200==0:assert np.array_equal(base.oracle(x,h),y)
    cnt['data_digest'].update(x.tobytes()+y.tobytes()+bytes([h]));x=np.repeat(x,base.G,0);y=np.repeat(y,base.G)
    n=x.shape[1];dyn=1
    eps=.25*torch.randn(h,len(x),dyn,m.d,generator=pr);cnt['noise_digest'].update(eps.numpy().tobytes())
    logits=m(torch.from_numpy(x),h);pp=logits.detach().softmax(-1).numpy();u=ar.random(len(x));cnt['action_digest'].update(u.tobytes());act=np.minimum((u[:,None]>np.cumsum(pp,axis=1)).sum(1),base.C-1)
    scores=(act==y).astype('f').reshape(base.BATCH,base.G);adv=(scores-scores.mean(1,keepdims=True)).reshape(-1)
    if objective=='ce':loss=F.cross_entropy(logits,torch.from_numpy(y))
    else:loss=(F.cross_entropy(logits,torch.from_numpy(act),reduction='none')*torch.from_numpy(adv)).mean()
    task=float(loss.detach());reg=None
    if lam:
        reg=penalty(m);loss=loss+lam*reg
        cnt['reg_pairs']+=3*len(PARAMS);cnt['reg_element_pairs']+=3*sum(dict(m.blocks[0].named_parameters())[k].numel() for k in PARAMS)
    opt.zero_grad();loss.backward();norm=nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step()
    cnt['updates']+=1;cnt['attempts']+=len(x);cnt['wins']+=int(scores.sum());cnt['mixed']+=int(((scores.sum(1)>0)&(scores.sum(1)<base.G)).sum());cnt['nonzero_grad']+=int(norm>1e-10);cnt['node_ticks']+=len(x)*h*dyn;cnt['attention_pair_ticks']+=len(x)*h*dyn*n
    return task,(None if reg is None else float(reg.detach())),float(norm)

def run(a):
    t=time.time();torch.manual_seed(a.seed);m,opt,dr,ar,pr,rec=load(a.seed,a.mode);lam=MODES[a.mode]
    cnt=base.counters();cnt.update(reg_pairs=0,reg_element_pairs=0);start=base.digest(m,opt);history=[];losses=[];regs=[];norms=[]
    init_sim=similarities(m)
    for i in range(a.steps):
        h=int(dr.integers(1,5));ls,rg,norm=update(m,opt,a.objective,h,dr,ar,pr,cnt,lam);losses.append(ls);norms.append(norm)
        if rg is not None:regs.append(rg)
        if i in (0,99,299,a.steps-1):history.append(dict(update=i+1,task_loss=ls,penalty=rg,grad_norm=norm,adjacent_cosine=similarities(m)['adjacent_mean']))
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);torch.save(m.state_dict(),p.with_suffix('.pt'))
    E=base.evaluate(m);R=dict(seed=a.seed,mode=a.mode,objective=a.objective,steps=a.steps,lam=lam,source_fork=rec['fork'],source_initial_eval=rec['eval'],source_file_sha256=hashlib.sha256((ROOT/'inputs'/f'prefix-static-{a.seed}-ce.pt').read_bytes()).hexdigest(),params=sum(v.numel() for v in m.parameters()),initial_model_opt_hash=start,init_similarity=init_sim,final_similarity=similarities(m),counts=base.seal(cnt),mean_task_loss=float(np.mean(losses)),mean_penalty=float(np.mean(regs)) if regs else None,mean_grad=float(np.mean(norms)),history=history,eval=E,final=base.digest(m),seconds=time.time()-t,torch=torch.__version__,numpy=np.__version__)
    base.save_json(p,R);print(a.seed,a.objective,a.mode,'native',E['8-4-random']['correct'],'15hop',E['16-15-long']['correct'],'all',E['16-15-long']['all_steps'],'cos',R['final_similarity']['adjacent_mean'],'seconds',R['seconds'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,choices=(42,43,44),required=True);p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--objective',choices=('ce','rl'),required=True);p.add_argument('--steps',type=int,default=600);p.add_argument('--out',required=True);a=p.parse_args();torch.set_num_threads(1);torch.set_num_interop_threads(1);run(a)
