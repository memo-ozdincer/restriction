"""From-scratch compute-budgeted Deep Thinking W2 qualification; source architecture retained."""
import argparse,gzip,hashlib,json,math,pathlib,random,time
from collections import defaultdict
import numpy as np
import torch
import torch.nn.functional as F
from vendor.dt_net_1d import dt_net_recall_1d
from vendor.easy_to_hard_data import PrefixSumDataset
ROOT=pathlib.Path(__file__).parent
WIDTH=64; MAX=30; BATCH=64; SEED=51901
RMAC=15*WIDTH*WIDTH+3*WIDTH
HMAC=3*(WIDTH*WIDTH+WIDTH*(WIDTH//2)+2*(WIDTH//2))
PMAC=3*WIDTH
# count MAC weighted backward=2x forward, scaled per training bit
BUDGET=1200*(3*MAX*RMAC+3*HMAC+3*PMAC)
MODES=('ordinary','noise','progressive','combined','gain')
def cfg(seed):
    torch.manual_seed(seed)
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    torch.backends.cudnn.deterministic=True
    torch.backends.cudnn.benchmark=False
    torch.set_num_threads(2)
def digest_state(m):
    return hashlib.sha256(b''.join(p.detach().cpu().numpy().tobytes() for p in m.state_dict().values())).hexdigest()
def checksum(*xs):
    return hashlib.sha256(b''.join(x.detach().cpu().numpy().tobytes() for x in xs)).hexdigest()
def data(base,n):
    d=PrefixSumDataset(str(base),num_bits=n,download=False)
    gold=np.bitwise_xor.accumulate((d.inputs[:,0].numpy()>0).astype(np.int64),axis=1)
    assert np.array_equal(d.targets.numpy(),gold)
    return d.inputs.float(),d.targets.long()
def splits(n):
    ix=torch.randperm(n,generator=torch.Generator().manual_seed(42))
    return ix[:int(n*.8)],ix[int(n*.8):]
def order(tr):
    rng=torch.Generator().manual_seed(SEED+1)
    while True:
        indices=tr[torch.randperm(len(tr),generator=rng)]
        for i in range(0,len(tr)-BATCH+1,BATCH):
            yield indices[i:i+BATCH]
def step(net,x,h):
    return net.recur_block(torch.cat([h,x],1))
def perturb(h,rng,relative=.2,floor=0.):
    rms=h.detach().square().mean((1,2),keepdim=True).sqrt().clamp_min(floor)
    return relative*rms*torch.randn(h.shape,device=h.device,dtype=h.dtype,generator=rng)
def smoke():
    cfg(SEED); net=dt_net_recall_1d(WIDTH); net.train()
    x=torch.rand(2,1,32)-.5
    def native(n,k):
        with torch.no_grad():
            _,h=net(x,iters_to_do=n)
        z,_=net(x,iters_to_do=k,interim_thought=h.detach())
        return z
    with torch.no_grad():
        h=net.projection(x)
        for _ in range(5):h=step(net,x,h)
        a=net.head(h); b=native(2,3)
        c,_=net(x,iters_to_do=5)
    assert torch.equal(a,b) and torch.equal(a,c)
    print('CPU vendor-forward parity bit-identical',checksum(a),flush=True)
def train(args):
    cfg(SEED)
    dev=torch.device(args.device)
    net=dt_net_recall_1d(WIDTH).to(dev).train()
    assert all(p.dtype==torch.float32 for p in net.parameters())
    initial=digest_state(net)
    opt=torch.optim.Adam(net.parameters(),lr=.001,weight_decay=.0002)
    X,Y=data(args.data,32); tr,_=splits(len(X)); X=X.to(dev);Y=Y.to(dev)
    stream=order(tr); sched=random.Random(SEED+2)
    rng=torch.Generator(device=dev).manual_seed(SEED+3)
    is_prog=args.mode in ('progressive','combined')
    is_noise=args.mode in ('noise','combined')
    is_gain=args.mode=='gain'
    used=0;nupdates=0;counts=defaultdict(int);metrics=[];started=time.monotonic();recent=[]
    datahash=hashlib.sha256();schedulehash=hashlib.sha256()
    while True:
        n=sched.randrange(MAX) if is_prog else 0
        k=sched.randrange(1,MAX-n+1) if is_prog else MAX
        project_b=int(n==0)
        rf=n+k+2*int(is_gain);rb=k+2*int(is_gain)
        cost=(rf+2*rb)*RMAC+3*HMAC+(1+2*project_b)*PMAC
        if used+cost>BUDGET:break
        ids=next(stream); x=X[ids];y=Y[ids]
        datahash.update(ids.numpy().tobytes());schedulehash.update(bytes((n,k)))
        opt.zero_grad(set_to_none=True)
        for group in opt.param_groups:group['lr']=.001*min(1,(used+cost)/(.1*BUDGET))
        if n:
            with torch.no_grad():
                h=net.projection(x)
                for _ in range(n):
                    h=step(net,x,h)
                    if is_noise:h=h+perturb(h,rng)
            h=h.detach()
        else:h=net.projection(x)
        for _ in range(k):
            prior=h
            h=step(net,x,prior)
            if is_noise:h=h+perturb(h,rng)
        z=net.head(h)
        term=F.cross_entropy(z,y)
        gain=torch.zeros((),device=dev)
        if is_gain:
            h1=prior.detach();e=perturb(h1,rng,.01,.01)
            delta=(step(net,x,h1+e)-step(net,x,h1)).square().sum((1,2))
            ratio=(delta/e.square().sum((1,2)).clamp_min(1e-12)).clamp_min(1e-12).sqrt()
            gain=(ratio-1).relu().square().mean()
        loss=term+.1*gain
        assert torch.isfinite(loss)
        loss.backward()
        g=torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
        assert torch.isfinite(g)
        opt.step()
        nupdates+=1;used+=cost
        counts['recur_forward']+=rf*BATCH*32;counts['recur_backward']+=rb*BATCH*32
        counts['head_forward']+=BATCH*32;counts['head_backward']+=BATCH*32
        counts['proj_forward']+=BATCH*32;counts['proj_backward']+=project_b*BATCH*32
        exact=(z.argmax(1)==y).all(1).float().mean()
        recent.append((float(term.detach()),float(gain.detach()),float(exact),float(g)))
        if nupdates%100==0 or nupdates==1:
            arr=np.asarray(recent);recent=[]
            row=dict(updates=nupdates,work=used/BUDGET,term=float(arr[:,0].mean()),gain=float(arr[:,1].mean()),exact=float(arr[:,2].mean()),grad=float(arr[:,3].mean()),max_grad=float(arr[:,3].max()),seconds=time.monotonic()-started)
            metrics.append(row);print(args.mode,row,flush=True)
        if nupdates==1200 and used<BUDGET:
            torch.save(net.state_dict(),args.out/'step1200.pth')
    assert nupdates>0
    torch.save(net.state_dict(),args.out/'final.pth')
    rec=dict(mode=args.mode,seed=SEED,width=WIDTH,params=sum(p.numel() for p in net.parameters()),initial=initial,final=digest_state(net),updates=nupdates,samples=nupdates*BATCH,work_per_bit=used,work_budget_per_bit=BUDGET,active_mac_proxy=used*BATCH*32,counts=dict(counts),data_stream_sha=datahash.hexdigest(),schedule_sha=schedulehash.hexdigest(),metrics=metrics,wall=time.monotonic()-started,torch=torch.__version__,device=str(dev))
    (args.out/'train.json').write_text(json.dumps(rec,indent=2)+'\n')
def evalbank(base,w):
    if w==1024:
        X=(torch.rand(16,w,generator=torch.Generator().manual_seed(51900+w))>=.5).float().unsqueeze(1)-.5
        Y=torch.from_numpy(np.bitwise_xor.accumulate((X[:,0].numpy()>0).astype(np.int64),axis=1));ids=torch.arange(len(X))
    else:
        X,Y=data(base,w)
        if w==32:
            _,va=splits(len(X));ids=va[torch.randperm(len(va),generator=torch.Generator().manual_seed(51900+w))[:128]]
        else:ids=torch.randperm(len(X),generator=torch.Generator().manual_seed(51900+w))[:64]
        X,Y=X[ids],Y[ids]
    assert np.array_equal(Y.numpy(),np.bitwise_xor.accumulate((X[:,0].numpy()>0).astype(np.int64),axis=1))
    return X,Y,ids
@torch.inference_mode()
def eval_width(net,args,w,pert):
    X,Y,ids=evalbank(args.data,w)
    dev=torch.device(args.device); rng=torch.Generator(device=dev).manual_seed(SEED+100+w)
    horizon=max(MAX,w);at=int(.75*w)
    errors=None; margins=[]; norms=[]; wall=time.monotonic()
    for i in range(0,len(X),16):
        x=X[i:i+16].to(dev);y=Y[i:i+16].to(dev)
        h=net.projection(x);rows=[]
        for t in range(1,horizon+1):
            h=step(net,x,h)
            if pert and t==at+1:h=h+perturb(h,rng)
            z=net.head(h)
            err=(z.argmax(1)!=y).sum(1);rows.append(err)
            if t in (at,at+1,horizon):
                target=z.gather(1,y[:,None,:]).squeeze(1);other=z.gather(1,(1-y)[:,None,:]).squeeze(1)
                margins.append(dict(batch_start=i,tick=t,min_by_case=(target-other).amin(1).cpu().tolist()))
                norms.append(dict(batch_start=i,tick=t,rms_by_case=h.square().mean((1,2)).sqrt().cpu().tolist()))
        ar=torch.stack(rows,1).cpu().numpy()
        errors=ar if errors is None else np.concatenate([errors,ar])
    exact=errors==0
    persistent=[]
    for row in exact:
        bad=np.flatnonzero(~row)
        persistent.append(None if len(bad) and bad[-1]==horizon-1 else (int(bad[-1]+2) if len(bad) else 1))
    rec=dict(width=w,perturbed=pert,N=len(X),ids=ids.tolist(),bank_hash=checksum(X,Y,ids),horizon=horizon,perturb_after_tick=at,exact=exact.sum(0).tolist(),errors=errors.sum(0).tolist(),case_errors=errors.tolist(),first_persistent=persistent,margin=margins,norms=norms,wall=time.monotonic()-wall)
    print('eval',args.mode,w,pert,'final',rec['exact'][-1],'time',rec['wall'],flush=True)
    return rec
def evaluate(args):
    cfg(SEED);net=dt_net_recall_1d(WIDTH).to(args.device).eval()
    net.load_state_dict(torch.load(args.out/args.model,map_location=args.device,weights_only=True),strict=True)
    ev=[]
    for w in (32,128,512,1024):
        ev.append(eval_width(net,args,w,False))
        ev.append(eval_width(net,args,w,True))
    # case arrays gzip; all evidence replayable.
    with gzip.open(args.out/(args.model.replace('.pth','')+'-eval.json.gz'),'wt') as f:json.dump(dict(mode=args.mode,weights=digest_state(net),panels=ev),f,separators=(',',':'))
def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=('smoke','train','eval'));p.add_argument('--mode',choices=MODES);p.add_argument('--data',type=pathlib.Path);p.add_argument('--out',type=pathlib.Path);p.add_argument('--device',default='cuda');p.add_argument('--model',default='final.pth');a=p.parse_args()
    if a.phase=='smoke':smoke();return
    a.out.mkdir(exist_ok=True,parents=True)
    (train if a.phase=='train' else evaluate)(a)
if __name__=='__main__':main()
