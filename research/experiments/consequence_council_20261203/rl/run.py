import argparse,hashlib,json,time,os,sys
from pathlib import Path
import numpy as np
import torch
import baseline as r

B=32;G=128;N=4
def sample(lp,y,u):
    with torch.no_grad():
        c=lp.exp().cumsum(-1);a=(u[...,None]>c[:,None]).sum(-1).clamp_max(lp.shape[1]-1)
        z=(a==y[:,None]).all(-1).float()
    return a,z
def advantage(z):
    return (z-z.mean(1,keepdims=True))/(z.std(1,unbiased=False,keepdims=True)+1e-8)
def joint(z,w):
    a,b=z.mean(1,keepdims=True),w.mean(1,keepdims=True);q=a*b
    den=(q*(1-q)).sqrt()+1e-8
    return b*(z-a)/den,a*(w-b)/den
def score(lp,acts,adv):
    n=lp.shape[1];coeff=torch.zeros_like(lp)
    coeff.scatter_add_(2,acts.transpose(1,2),adv[:,None,:].expand(-1,n,-1))
    return -(coeff*lp).sum()/(B*G)
def test_joint():
    z=torch.tensor([[0.,1.,1.],[1.,0.,1.],[0.,0.,0.],[1.,1.,1.]])
    w=torch.tensor([[1.,1.,0.],[0.,1.,1.],[1.,1.,0.],[1.,1.,1.]])
    pair=z[:,:,None]*w[:,None,:]
    adv=(pair-pair.mean((1,2),keepdims=True))/(pair.std((1,2),unbiased=False,keepdims=True)+1e-8)
    a,b=joint(z,w)
    assert torch.allclose(a,adv.mean(2)) and torch.allclose(b,adv.mean(1))
    # Full explicit gradient on complete sampled logprob sums.
    x=torch.randn(4,3,requires_grad=True);y=torch.randn(4,3,requires_grad=True)
    direct=-(adv*(x[:,:,None]+y[:,None,:])).mean()
    fast=-(a*x+b*y).mean()
    ga=torch.autograd.grad(direct,(x,y),retain_graph=True);gb=torch.autograd.grad(fast,(x,y))
    assert all(torch.allclose(u,v) for u,v in zip(ga,gb))
def bank(n,p,kind):
    return r.bank(n,p,kind,128,641100+100*n+p+1000*(kind=='random'))
@torch.no_grad()
def evaluate(m,ns=(4,)):
    raw={};ev={}
    for n in ns:
        for p in (1,2):
            for kind in ('cycle','random'):
                ids,f,y=bank(n,p,kind);pa=r.pred(m,ids,f,p,torch.device('cpu'))
                k=f'{n}-{p}-{kind}';ev[k]=int((pa==y).all(1).sum())
                for name,v in [('ids',ids),('f',f),('y',y),('pred',pa)]:raw[k+'_'+name]=v
        ids,f,g,y,yy=r.cfb(n,2,128,642100+100*n)
        pa=r.pred(m,ids,f,2,torch.device('cpu'));pb=r.pred(m,ids,g,2,torch.device('cpu'))
        k=f'{n}-p2-pair';ev[k]=int(((pa==y).all(1)&(pb==yy).all(1)).sum())
        for name,v in [('ids',ids),('f',f),('g',g),('y',y),('yy',yy),('pa',pa),('pb',pb)]:raw[k+'_'+name]=v
    return ev,raw
def main():
    a=argparse.ArgumentParser();a.add_argument('--seed',type=int,required=True);a.add_argument('--mode',choices=['independent','conjunction','staged','alternating'],required=True);a.add_argument('--steps',type=int,default=1500);a.add_argument('--out',type=Path,required=True);args=a.parse_args()
    torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);test_joint();torch.manual_seed(args.seed)
    m=r.Model('static-key');init=r.sh(m);opt=torch.optim.AdamW(m.parameters(),lr=.001);rng=np.random.default_rng(770500+args.seed);ar=np.random.default_rng(770600+args.seed)
    args.out.mkdir(exist_ok=True,parents=True);history=[];snap={};start=time.time();datahash=hashlib.sha256();uniformhash=hashlib.sha256();actionhash=hashlib.sha256();rewardhash=hashlib.sha256()
    out= args.out
    heldout=set()
    for n in (4,6,8,16,64):
        for p in (1,2):
            for kind in ('cycle','random'):
                ids,f,y=bank(n,p,kind);heldout.update(r.digest(ids,f,p))
        ids,f,g,y,yy=r.cfb(n,2,128,642100+100*n);heldout.update(r.digest(ids,f,2));heldout.update(r.digest(ids,g,2))
    for t in range(args.steps):
        ids,f,y2=r.gen(rng,B,N,2);y1=f
        while any(set(r.digest(ids,f,p))&heldout for p in (1,2)):ids,f,y2=r.gen(rng,B,N,2);y1=f
        datahash.update(ids.tobytes()+f.tobytes());U=ar.random((2,B,G,N),dtype=np.float32);uniformhash.update(U.tobytes())
        x=torch.from_numpy(r.xbits(ids,f));y=torch.from_numpy(np.stack((y1,y2)))
        z=m(x,1,trace=True).transpose(0,1).log_softmax(-1)
        aa=[];rr=[]
        for i in range(2):
            act,rew=sample(z[i].detach(),y[i],torch.from_numpy(U[i]));aa.append(act);rr.append(rew)
            actionhash.update(act.numpy().astype(np.uint8).tobytes());rewardhash.update(rew.numpy().astype(np.uint8).tobytes())
        if args.mode=='conjunction':adv=list(joint(*rr))
        else:adv=[advantage(w) for w in rr]
        if args.mode=='staged' and t<args.steps//2:adv[0]=torch.zeros_like(adv[0])
        if args.mode=='alternating':adv[1-t%2]=torch.zeros_like(adv[1-t%2])
        l=[score(z[i],aa[i],adv[i]) for i in range(2)];loss=sum(l)/2
        # Actual per-root probabilities and mode identity contribution diagnostic labels; NEVER part of loss.
        with torch.no_grad():
            q=z.gather(-1,y[...,None]).squeeze(-1).sum(-1).exp()
            greedy=z.argmax(-1).eq(y).all(-1)
            sr=torch.stack(rr).sum(-1);mixed=(sr>0)&(sr<G);identity=np.all(y2==np.arange(N),axis=1)
            history.append(dict(t=t,loss=float(loss),success1=int(sr[0].sum()),success2=int(sr[1].sum()),joint_virtual=int((sr[0]*sr[1]).sum()),mixed1=int(mixed[0].sum()),mixed2=int(mixed[1].sum()),joint_active=int(((sr[0]>0)&(sr[1]>0)&(sr[0]*sr[1]<G*G)).sum()),p2_identity_success=int(sr[1,identity].sum()),p2_other_success=int(sr[1,~identity].sum()),q1=float(q[0].mean()),q2=float(q[1].mean()),q2_nonidentity=float(q[1,~identity].mean()) if (~identity).any() else None,greedy1=int(greedy[0].sum()),greedy2=int(greedy[1].sum()),adv1=float(adv[0].abs().mean()),adv2=float(adv[1].abs().mean())))
            if t%50==0 or t==args.steps-1:
                for k,v in [('ids',ids),('f',f),('y',y.numpy()),('actions',torch.stack(aa).numpy().astype(np.uint8)),('rewards',torch.stack(rr).numpy().astype(np.uint8)),('logps',z.detach().numpy()),('uniform',U),('adv',torch.stack(adv).numpy())]:
                    snap[f'{t}_{k}']=v
        opt.zero_grad(set_to_none=True);loss.backward();opt.step()
        if (t+1)%100==0:
            tail=history[-100:];print(args.mode,args.seed,t+1,'q1/q2',*[round(np.mean([v[k] for v in tail]),4) for k in ('q1','q2')],'success2',sum(v['success2'] for v in tail),'active',sum(v['joint_active'] for v in tail),'sec',round(time.time()-start,2),flush=True)
    m.eval();ev,raw=evaluate(m);gate=all(ev[f'4-{p}-{k}']>=116 for p in (1,2) for k in ('cycle','random')) and ev['4-p2-pair']>=103
    if gate:
        ev2,raw2=evaluate(m,ns=(6,8,16,64));ev.update(ev2);raw.update(raw2)
    report=dict(seed=args.seed,mode=args.mode,steps=args.steps,model_sha=r.sh(m),init_sha=init,data_sha=datahash.hexdigest(),uniform_sha=uniformhash.hexdigest(),action_sha=actionhash.hexdigest(),reward_sha=rewardhash.hexdigest(),params=sum(p.numel() for p in m.parameters()),gate=gate,eval=ev,physical_proposals=2*B*G*args.steps,virtual_conjunction_pairs=B*G*G*args.steps,root_batches=args.steps,block_node_ticks=B*N*args.steps,decoder_pair_ticks=2*B*N*N*args.steps,attention_pair_ticks=B*N*N*args.steps,runtime=time.time()-start,torch=torch.__version__,sum={k:sum(v[k] for v in history) for k in ('success1','success2','joint_virtual','mixed1','mixed2','joint_active','p2_identity_success','p2_other_success')})
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n');(out/'history.json').write_text(json.dumps(history,separators=(',',':'))+'\n')
    np.savez_compressed(out/'raw.npz',**snap);np.savez_compressed(out/'eval.npz',**raw);torch.save({'model':m.state_dict(),'model_hash':r.sh(m)},out/'model.pt');print('FINAL',report,flush=True)
if __name__=='__main__':main()
