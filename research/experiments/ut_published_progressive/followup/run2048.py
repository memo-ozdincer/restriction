import argparse,ast,hashlib,json,random,time
from pathlib import Path
import numpy as np
import torch
from torch.nn import functional as F
from vendor.dt_net_1d import dt_net_recall_1d
from vendor.easy_to_hard_data import PrefixSumDataset
from vendor.make_prefixsums import get_target

ROOT=Path(__file__).parent
B=16;STEPS=48;MAX=30;SEED=20261202
PERTURB=.2
MODEL=ROOT/'model_best.pth'
DATA=ROOT/'data'

def digest(w):
    return hashlib.sha256(b''.join(p.detach().cpu().numpy().tobytes() for p in w.values())).hexdigest()

def load_published():
    cp=torch.load(MODEL,map_location='cpu',weights_only=True)
    net=dt_net_recall_1d(400)
    w={k.removeprefix('module.'):v for k,v in cp['net'].items()}
    net.load_state_dict(w,strict=True)
    opt=torch.optim.Adam(net.parameters(),lr=.001,weight_decay=.0002)
    opt.load_state_dict(cp['optimizer'])
    return net,opt,cp['epoch']

def prefix_data(n):
    ds=PrefixSumDataset(str(DATA),num_bits=n,download=False)
    independent=torch.from_numpy(np.bitwise_xor.accumulate((ds.inputs[:,0].numpy()>0).astype(np.int64),axis=1))
    assert torch.equal(ds.targets,independent)
    return ds

def split(ds):
    a=int(.8*len(ds));return torch.utils.data.random_split(ds,[a,len(ds)-a],generator=torch.Generator().manual_seed(42))

def train(a):
    t=time.time();net,opt,epoch=load_published();net.train()
    original=digest(net.state_dict())
    ds=prefix_data(32);tr,val=split(ds)
    gen=torch.Generator().manual_seed(SEED)
    inds=torch.randperm(len(tr),generator=gen)[:B*STEPS].reshape(STEPS,B)
    # Run exact upstream function body without importing unused legacy CLI dependencies.
    tree=ast.parse((ROOT/'vendor/training.py').read_text())
    definition=next(s for s in tree.body if isinstance(s,ast.FunctionDef) and s.name=='get_output_for_prog_loss')
    rng=random.Random(SEED+1);schedule=[]
    def randrange(*args):
        z=rng.randrange(*args);schedule.append(z);return z
    ns={'randrange':randrange}
    exec(compile(ast.Module(body=[definition],type_ignores=[]),str(ROOT/'vendor/training.py'),'exec'),ns)
    prog=ns['get_output_for_prog_loss']
    nrng=torch.Generator().manual_seed(SEED+2)
    hashes={k:hashlib.sha256() for k in ('data','noise','schedule')}
    metrics=[];rms=[];num_hooks=0
    def hook(m,inp,out):
        nonlocal num_hooks
        num_hooks+=1
        norm=out.detach().square().mean((1,2),keepdim=True).sqrt()
        eps=torch.randn(out.shape,generator=nrng,dtype=out.dtype)
        hashes['noise'].update(eps.numpy().tobytes())
        rms.append(float(norm.mean()))
        return out+PERTURB*norm*eps if a.mode=='noise' else out
    h=net.recur_block.register_forward_hook(hook)
    forward_ticks=back_ticks=0
    initial_opt_hash=hashlib.sha256()
    for v in opt.state.values():
        for k in sorted(v):
            val=v[k]
            if torch.is_tensor(val):initial_opt_hash.update(val.numpy().tobytes())
            else:initial_opt_hash.update(str(val).encode())
    for i,ii in enumerate(inds):
        ids=torch.tensor([tr.indices[k] for k in ii])
        x,y=ds.inputs[ids],ds.targets[ids]
        hashes['data'].update(ids.numpy().tobytes()+x.numpy().tobytes()+y.numpy().tobytes())
        opt.zero_grad()
        # Unused in alpha=1 objective, retained for upstream accuracy/compute.
        with torch.no_grad():full,_=net(x,iters_to_do=MAX)
        z,k=prog(x,MAX,net);n=schedule[-2]
        assert schedule[-1]==k and n+k<=MAX
        hashes['schedule'].update(bytes((n,k)))
        loss=F.cross_entropy(z,y,reduction='none').mean()
        loss.backward();norm=torch.nn.utils.clip_grad_norm_(net.parameters(),1.);opt.step()
        forward_ticks += B*32*(MAX+n+k);back_ticks += B*32*k
        metrics.append(dict(step=i+1,n=n,k=k,loss=float(loss.detach()),grad_norm=float(norm),full_correct=int((full.argmax(1)==y).all(1).sum())))
        if (i+1)%8==0:print(a.mode,i+1,metrics[-1],flush=True)
    h.remove()
    assert num_hooks==sum(MAX+m['n']+m['k'] for m in metrics)
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True)
    torch.save(net.state_dict(),p.with_suffix('.pth'))
    record=dict(mode=a.mode,source_epoch=epoch,params=sum(p.numel() for p in net.parameters()),
                initial_hash=original,optimizer_hash=initial_opt_hash.hexdigest(),final_hash=digest(net.state_dict()),
                lr=[g['lr'] for g in opt.param_groups],steps=STEPS,samples=B*STEPS,forward_node_ticks=forward_ticks,
                backward_node_ticks=back_ticks,noise_std_relative=PERTURB,activation_rms=dict(mean=float(np.mean(rms)),min=min(rms),max=max(rms)),
                stream_hashes={k:v.hexdigest() for k,v in hashes.items()},metrics=metrics,elapsed=time.time()-t,torch=torch.__version__)
    p.write_text(json.dumps(record,indent=2)+'\n')

def evbank(width):
    if width==2048:
        x=(torch.rand(8,width,generator=torch.Generator().manual_seed(992048))>=.5).float()
        y=torch.stack([get_target(v) for v in x]).long()
        x=x.unsqueeze(1)-.5
        ids=torch.arange(len(x))
    else:
        ds=prefix_data(width)
        if width==32:
            tr,val=split(ds)
            ii=torch.randperm(len(val),generator=torch.Generator().manual_seed(991032))[:128]
            ids=torch.tensor([val.indices[i] for i in ii])
        else:
            ids=torch.randperm(len(ds),generator=torch.Generator().manual_seed(991000+width))[:32]
        x,y=ds.inputs[ids],ds.targets[ids]
    assert np.array_equal(y.numpy(),np.bitwise_xor.accumulate((x[:,0].numpy()>0).astype(np.int64),axis=1))
    return x,y,ids

def evaluate(a):
    t=time.time();net,opt,epoch=load_published()
    if a.model:net.load_state_dict(torch.load(a.model,map_location='cpu',weights_only=True))
    net.eval();x,y,ids=evbank(a.width)
    horizon={32:30,128:120,512:320,1024:500,2048:500}[a.width]
    correct=[];incorrect_bits=[];expected=[]
    with torch.no_grad():
        for i in range(0,len(x),a.eval_batch):
            xx=x[i:i+a.eval_batch];yy=y[i:i+a.eval_batch]
            logits=net(xx,iters_to_do=horizon)
            equality=logits.argmax(2)==yy[:,None,:]
            correct.extend(equality.all(-1).numpy().tolist());incorrect_bits.extend((~equality).sum(-1).numpy().tolist())
            # Exact greedy is paper metric; p(product correct bits) is additional diagnostic.
            logp=F.log_softmax(logits,dim=2).gather(2,yy[:,None,None,:].expand(-1,horizon,1,-1)).squeeze(2)
            expected.extend(logp.sum(-1).exp().numpy().tolist())
            print(a.mode,a.width,'cases',min(i+a.eval_batch,len(x)),'/',len(x),'seconds',round(time.time()-t,1),flush=True)
    c=np.array(correct,dtype=bool);ib=np.asarray(incorrect_bits);ep=np.asarray(expected)
    peak=int(c.sum(0).argmax()+1)
    # Persistent correctness suffix within observed horizon; not a mathematical guarantee.
    first_persist=[]
    for row in c:
        if not row[-1]:first_persist.append(None)
        else:
            wrong=np.flatnonzero(~row)
            first_persist.append(int(wrong[-1]+2) if len(wrong) else 1)
    rec=dict(mode=a.mode,width=a.width,source_epoch=epoch,weights_hash=digest(net.state_dict()),params=sum(v.numel() for v in net.parameters()),
        N=len(x),horizon=horizon,ids=ids.tolist(),bank_hash=hashlib.sha256(x.numpy().tobytes()+y.numpy().tobytes()+ids.numpy().tobytes()).hexdigest(),
        correct=c.sum(0).tolist(),incorrect_bits=ib.sum(0).tolist(),expected=ep.mean(0).tolist(),case_correct=c.astype(int).tolist(),
        case_incorrect_bits=ib.tolist(),peak_tick=peak,peak_correct=int(c[:,peak-1].sum()),first_persistent=first_persist,
        elapsed=time.time()-t,torch=torch.__version__)
    p=Path(a.out);p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(rec,separators=(',',':'))+'\n')

def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=('train','eval'));p.add_argument('--mode',choices=('frozen','clean','noise'),required=True);p.add_argument('--width',type=int);p.add_argument('--out',required=True);p.add_argument('--model');p.add_argument('--eval-batch',type=int,default=8);p.add_argument('--threads',type=int,default=16);a=p.parse_args()
    torch.set_num_threads(a.threads);torch.set_num_interop_threads(1)
    (train if a.phase=='train' else evaluate)(a)
if __name__=='__main__':main()
