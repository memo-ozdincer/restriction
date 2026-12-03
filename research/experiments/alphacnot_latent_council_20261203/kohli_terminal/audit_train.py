import os,sys,copy,json,time,hashlib,math
from pathlib import Path
import torch
from torch import nn
import numpy as np
SRC=Path('/scratch/memoozd/rrl/ut-published-composition-20261202')
sys.path.insert(0,str(SRC))
import run as baseline
# imported source under a distinct filename in the launch command
B=32; K=8; STEPS=64
OUT=Path(os.environ['OUTPUT']); OUT.mkdir(parents=True,exist_ok=True)
MODE=sys.argv[1]
assert MODE in ('sampled','exact')
torch.set_num_threads(48); torch.set_num_interop_threads(1)
torch.manual_seed(4242); torch.use_deterministic_algorithms(True)
m,opt,vocab,cfg=baseline.load();m.eval()
ds=baseline.train_dataset(vocab); td=baseline.test_dataset(vocab)
plan=json.loads((SRC/'artifacts_manifest.json').read_text())['loops'][:STEPS]
rng=torch.Generator().manual_seed(620311)
def hash_state():
    return baseline.state_hash(m)
def tensorlist(x):return x.detach().cpu().tolist()
def logits(x,mask,T):
    m.num_iterations=T
    z=m(input_ids=x,attention_mask=mask).logits[:,-1,:]
    return z
def probs(x,y,mask,T):
    with torch.no_grad():
        z=baseline.logits_hook(m,T,x,mask)
        p=z.softmax(-1).gather(-1,y[:,None,None].expand(-1,T,1)).squeeze(-1)
        return p,z.argmax(-1)
def state():
    return dict(m=copy.deepcopy(m.state_dict()),o=copy.deepcopy(opt.state_dict()))
def step_loss(z,actions,adv,mode,y):
    if mode=='sampled':return -(z.log_softmax(-1).gather(-1,actions)*adv).mean()
    return -z.softmax(-1)[torch.arange(len(y)),y].mean()
def eval_panel(tag):
    inds=[];seen={}
    for i,r in enumerate(td.data):
        h=int(r['type'].split('hop')[0]);seen[h]=seen.get(h,0)+1
        if seen[h]<=(50 if h==12 else 20):inds.append(i)
    assert len(inds)==810
    records=[]
    for k in range(0,len(inds),64):
        x,y,mask,_,types=baseline.ebatch(td,inds[k:k+64]);p,pred=probs(x,y,mask,32)
        records.extend(dict(index=i,hop=int(t.split('hop')[0]),target=int(yy),p=pp,pred=pr) for i,t,yy,pp,pr in zip(inds[k:k+64],types,y.tolist(),p.tolist(),pred.tolist()))
    (OUT/f'eval_{tag}.json').write_text(json.dumps(records))
    return records
# smoke authentic original
ids=[i for i,r in enumerate(td.data) if r['type']=='12hop_test']
x,y,mask,_,_=baseline.ebatch(td,ids)
p,pr=probs(x,y,mask,8);good=int((pr[:,-1]==y).sum())
print('smoke',good,len(ids),flush=True);assert good>=40
initial=eval_panel('initial') if MODE=='sampled' else None
initial_hash=hash_state(); best=-1.0; witness=None; hist=[]
for i,T in enumerate(plan):
    x,y,mask,_=baseline.tbatch(ds,i)
    pre,_=probs(x,y,mask,T)
    # keep one pre-update state only; candidate overwritten in isolated scratch
    old=state() if MODE=='sampled' else None
    opt.zero_grad(set_to_none=True)
    z=logits(x,mask,T); q=z.detach().softmax(-1)
    actions=torch.multinomial(q,K,replacement=True,generator=rng)
    rewards=(actions==y[:,None]).float();mean=rewards.mean(1,keepdim=True);std=rewards.std(1,unbiased=False,keepdim=True)
    adv=torch.where(std>0,(rewards-mean)/std.clamp_min(1e-8),0.)
    loss=step_loss(z,actions,adv,MODE,y);loss.backward()
    gnorm=float(torch.nn.utils.clip_grad_norm_(m.parameters(),float('inf')))
    opt.step()
    post,_=probs(x,y,mask,T)
    delta=pre[:,-1]-post[:,-1]; qual=(adv.max(1).values>0)&(pre[:,-1]>.05)&(delta>0)
    row=dict(i=i,T=int(T),x=x.tolist(),y=y.tolist(),mask=mask.tolist(),actions=actions.tolist(),adv=adv.tolist(),reward=rewards.tolist(),pre=pre.tolist(),post=post.tolist(),loss=float(loss.detach()),gnorm=gnorm,mixed=int((std>0).sum()),credited_losses=int(qual.sum()))
    hist.append(row)
    if MODE=='sampled' and qual.any():
        rank=delta.masked_fill(~qual,-1)
        j=int(rank.argmax())
        if float(rank[j])>best:
            best=float(rank[j]);witness=dict(i=i,j=j,T=int(T),drop=best,post_hash=hash_state())
            torch.save(dict(pre=old,post=state(),row=row,witness=witness),OUT/'witness.pt')
    if i%8==0 or i==len(plan)-1:print(MODE,i,int(T),'mixed',row['mixed'],'loss',row['loss'],'best drop',best,flush=True)
    del old
(OUT/'history.json').write_text(json.dumps(hist))
end=eval_panel('end')
summary=dict(mode=MODE,cfg=cfg,initial_hash=initial_hash,final_hash=hash_state(),witness=witness,steps=len(hist),mixed=sum(h['mixed'] for h in hist),credited_losses=sum(h['credited_losses'] for h in hist),loop_calls=int(sum(plan)*B),rollouts=len(hist)*B*K)
(OUT/'summary.json').write_text(json.dumps(summary,indent=2))
torch.save(m.state_dict(),OUT/'final.pt')
print('completed',summary['mixed'],summary['credited_losses'],witness,flush=True)
