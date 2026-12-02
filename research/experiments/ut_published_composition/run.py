"""Paired continuation of the actual Loop, Think & Generalize 12-hop dynamic model."""
import argparse,hashlib,json,os,random,time
from pathlib import Path
import numpy as np
import torch
from torch.nn import functional as F
from transformers import GPT2Config
from upstream.gpt_utils_extrapolation import RecurrentGPT2Block,CompositionDataset,CompositionTestDataset,load_vocab,custom_collate,custom_collate_test

ROOT=Path(__file__).resolve().parent
A=ROOT/'artifacts'
SEED=4242
B=32
TMAX=32

def settings():
    nth=int(os.environ.get('UT_THREADS','24'))
    torch.set_num_threads(nth);torch.set_num_interop_threads(1)
    random.seed(SEED);np.random.seed(SEED);torch.manual_seed(SEED)

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()

def state_hash(m):
    h=hashlib.sha256()
    for k,v in sorted(m.state_dict().items()):
        h.update(k.encode());h.update(v.detach().contiguous().numpy().tobytes())
    return h.hexdigest()

def load():
    vocab,V=load_vocab(A/'vocab.json')
    c=GPT2Config(vocab_size=V,n_positions=50,n_ctx=50,n_embd=768,n_layer=4,n_head=12,embd_pdrop=0.,_attn_implementation='eager')
    m=RecurrentGPT2Block(c,1,positional_embedding_type='none',input_injection=False)
    ck=torch.load(A/'checkpoint_epoch_5019.pt',map_location='cpu',weights_only=True)
    sd={k.removeprefix('_orig_mod.'):v for k,v in ck['model_state_dict'].items()}
    m.load_state_dict(sd,strict=True)
    opt=torch.optim.AdamW(m.parameters(),lr=2e-5,weight_decay=.01)
    if 'optimizer_state_dict' in ck:
        opt.load_state_dict(ck['optimizer_state_dict']);restored=True
    else:restored=False
    old_groups=[{k:v for k,v in g.items() if k!='params'} for g in opt.param_groups]
    for g in opt.param_groups:g['lr']=2e-5
    cfg=dict(params=sum(p.numel() for p in m.parameters()),checkpoint_epoch=ck.get('epoch'),optimizer_restored=restored,upstream_optimizer_groups=old_groups,continuation_lr=2e-5,
             source_state_hash=state_hash(m),vocab_size=V,torch=torch.__version__,transformers=__import__('transformers').__version__,dtype='cpu-bf16 autocast training, fp32 evaluation',
             embd_pdrop=c.embd_pdrop,resid_pdrop=c.resid_pdrop,attn_pdrop=c.attn_pdrop,
             config=c.to_dict(),threads=torch.get_num_threads())
    del ck,sd
    return m,opt,vocab,cfg

def train_dataset(vocab):
    return CompositionDataset(vocab,json.loads((A/'train_subset.json').read_text()))

def test_dataset(vocab):
    return CompositionTestDataset(A,'test_subset.json',vocab)

def tbatch(ds,i):
    return custom_collate([ds[j] for j in range(i*B,(i+1)*B)],max_len=50)

def ebatch(ds,indices):
    return custom_collate_test([ds[int(j)] for j in indices],max_len=50)

def logits_hook(m,T,x,mask):
    records=[]
    def hook(block,inp,out):
        h=out[0]
        records.append(m.lm_head(m.ln_f(h))[:,-1,:].detach())
    m.num_iterations=T
    hh=m.blocks[-1].register_forward_hook(hook)
    try:z=m(input_ids=x,attention_mask=mask).logits[:,-1,:]
    finally:hh.remove()
    assert len(records)==T
    assert torch.equal(records[-1],z) or torch.allclose(records[-1],z,rtol=1e-5,atol=1e-5),(records[-1]-z).abs().max()
    return torch.stack(records,dim=1)

def adaptive(z,max_t,eps,entropy):
    z=z[:,:max_t];lp=z.log_softmax(-1);p=lp.exp()
    e=-(p*lp).sum(-1)
    kl=(p[:,1:]*(lp[:,1:]-lp[:,:-1])).sum(-1)
    ok=(kl<eps)&(e[:,1:]<entropy)
    idx=torch.where(ok.any(-1),ok.float().argmax(-1)+1,torch.full((z.shape[0],),max_t-1,dtype=torch.long))
    pred=z[torch.arange(len(idx)),idx].argmax(-1)
    return pred,idx+1

@torch.no_grad()
def smoke(m,opt,vocab,cfg):
    m.eval();ds=test_dataset(vocab)
    ids=[i for i,r in enumerate(ds.data) if r['type']=='12hop_test'];assert len(ids)==50
    x,y,mask,length,ty=ebatch(ds,ids)
    z=logits_hook(m,8,x,mask)
    good=int((z[:,-1].argmax(-1)==y).sum());print('frozen 12hop compatibility',good,'/50',flush=True)
    # Verify small adaptive helper agrees with identical logits and published code defaults.
    m.num_iterations=8
    sub=slice(0,8)
    direct=m.forward_adapative_ent(x[sub],mask[sub],length[sub],pred_pos='last_token')
    a,steps=adaptive(z[sub],8,.5,3+12/50)
    assert torch.equal(a,direct['final_logits'][:,-1].argmax(-1)) and torch.equal(steps,direct['iterations_used'])
    gate=dict(good=good,n=50,qualifies=good>=40,cfg=cfg,adaptive_smoke='matched upstream')
    return gate

def benchmark(m,vocab):
    # Compute-only timing, no optimization step, no outcomes inspected.
    ds=train_dataset(vocab);x,y,mask,length=tbatch(ds,0)
    m.train();m.num_iterations=4;torch.manual_seed(SEED);m.zero_grad(set_to_none=True)
    t=time.monotonic()
    with torch.autocast('cpu',dtype=torch.bfloat16):z=m(x,mask).logits[:,-1,:];loss=F.cross_entropy(z,y)
    loss.backward();seconds=time.monotonic()-t
    m.zero_grad(set_to_none=True)
    return seconds

def perturb_hook(m,sigma,generator):
    cnt=dict(draws=0,hidden_rms_sum=0.,noise_rms_sum=0.,loops=0)
    def hook(block,inp,out):
        h=out[0]
        with torch.no_grad():
            rms=h.detach().float().square().mean(-1,keepdims=True).sqrt()
            eps=torch.randn(h.shape,generator=generator,dtype=torch.float32)*rms
            cnt['draws']+=eps.numel();cnt['hidden_rms_sum']+=float(rms.mean());cnt['noise_rms_sum']+=float(eps.square().mean().sqrt())*sigma;cnt['loops']+=1
        if sigma==0:return out
        return (h+(sigma*eps).to(h.dtype),*out[1:])
    return m.blocks[-1].register_forward_hook(hook),cnt

def train(m,opt,vocab,sigma,steps):
    ds=train_dataset(vocab);meta=json.loads((ROOT/'artifacts_manifest.json').read_text());plan=meta['loops'][:steps]
    arng=torch.Generator().manual_seed(73142)
    torch.manual_seed(SEED+1);h,c=perturb_hook(m,sigma,arng);m.train();ts=time.monotonic()
    history=[];sha=hashlib.sha256()
    try:
        for i,T in enumerate(plan):
            x,y,mask,length=tbatch(ds,i);sha.update(x.numpy().tobytes()+y.numpy().tobytes());m.num_iterations=T
            opt.zero_grad(set_to_none=True)
            with torch.autocast('cpu',dtype=torch.bfloat16):z=m(x,mask).logits[:,-1,:];loss=F.cross_entropy(z,y)
            loss.backward();opt.step()
            v=float(loss.detach());assert np.isfinite(v),(i,v)
            history.append(dict(update=i+1,loops=T,loss=v,train_correct=int((z.detach().argmax(-1)==y).sum())))
            if i==0 or (i+1)%10==0:print('training',sigma,i+1,'/',steps,'loss',v,'s',time.monotonic()-ts,flush=True)
    finally:h.remove()
    return dict(steps=steps,examples=steps*B,loop_plan=plan,token_ticks=B*50*sum(plan),attention_pair_ticks=B*50*50*sum(plan)*4,
                transformer_layer_token_ticks=B*50*sum(plan)*4,bank_sha256=sha.hexdigest(),history=history,perturbation=c,seconds=time.monotonic()-ts)

@torch.no_grad()
def evaluate(m,vocab,TMAX=32):
    ds=test_dataset(vocab);m.eval();seen={};inds=[]
    for i,r in enumerate(ds.data):
        h=int(r['type'].split('hop')[0]);seen[h]=seen.get(h,0)+1
        if seen[h] <= (50 if h==12 else 20):inds.append(i)
    assert len(inds)==810
    p=[];yt=[];hops=[];margins=[];halting={f'{lab}-{T}':[] for lab in ('paper','code') for T in (16,32)}
    started=time.monotonic()
    for i in range(0,len(inds),64):
        x,y,mask,length,ty=ebatch(ds,inds[i:i+64])
        z=logits_hook(m,TMAX,x,mask);pred=z.argmax(-1);true=z.gather(-1,y[:,None,None].expand(-1,TMAX,1)).squeeze(-1)
        oth=z.clone().scatter_(-1,y[:,None,None].expand(-1,TMAX,1),float('-inf')).max(-1).values
        p.append(pred.numpy());yt.append(y.numpy());margins.append((true-oth).numpy());hops.extend(int(t.split('hop')[0]) for t in ty)
        for lab,eps,ent in [('paper',.01,3.),('code',.5,3+12/50)]:
            for T in (16,32):
                ap,steps=adaptive(z,T,eps,ent);halting[f'{lab}-{T}'].append(np.stack([ap.numpy(),steps.numpy()],1))
        if (i//64)%5==0:print('eval batch',i,'/',len(inds),'s',time.monotonic()-started,flush=True)
    p=np.concatenate(p);y=np.concatenate(yt);hops=np.array(hops);mar=np.concatenate(margins);halting={k:np.concatenate(v) for k,v in halting.items()}
    good=p==y[:,None];r={}
    for h in sorted(set(hops)):
        ii=hops==h;gg=good[ii];first=np.where(gg.any(1),gg.argmax(1)+1,0);persistent=np.logical_and.accumulate(gg[:,::-1],1)[:,::-1]
        d=dict(n=int(ii.sum()),correct_counts=gg.sum(0).tolist(),mean_margin=mar[ii].mean(0).tolist(),ever_correct=int(gg.any(1).sum()),
               first_hit_hist=np.bincount(first,minlength=TMAX+1).tolist(),persistent_counts=persistent.sum(0).tolist(),
               retain_16_to32=int((gg[:,15]&gg[:,15:].all(1)).sum()),correct_16=int(gg[:,15].sum()),
               halting={k:dict(correct=int((v[ii,0]==y[ii]).sum()),mean_steps=float(v[ii,1].mean()),step_hist=np.bincount(v[ii,1],minlength=TMAX+1).tolist()) for k,v in halting.items()})
        r[str(h)]=d
    return dict(per_hop=r,predictions=p.tolist(),target=y.tolist(),hops=hops.tolist(),adaptive_predictions={k:v.tolist() for k,v in halting.items()},seconds=time.monotonic()-started)

def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=['smoke','frozen','fixed','noise10','noise30'],required=True);p.add_argument('--steps',type=int,default=100);p.add_argument('--out',required=True);a=p.parse_args()
    settings();m,opt,vocab,cfg=load();out=Path(a.out);t=time.monotonic()
    if a.mode=='smoke':
        gate=smoke(m,opt,vocab,cfg)
        if gate['qualifies']:
            sec=benchmark(m,vocab);gate['benchmark_seconds']=sec;gate['steps']=32 if sec>5 else 100
        out.write_text(json.dumps(gate,indent=2)+'\n');print('smoke',gate['qualifies'],'steps',gate.get('steps'),flush=True);return
    tr=None
    if a.mode!='frozen':
        tr=train(m,opt,vocab,{'fixed':0.0,'noise10':.1,'noise30':.3}[a.mode],a.steps)
        weightfile=out.with_suffix('.pt');torch.save(m.state_dict(),weightfile)
        weights=dict(file=weightfile.name,sha256=sha(weightfile),state_hash=state_hash(m))
    else:weights=dict(state_hash=state_hash(m))
    e=evaluate(m,vocab,TMAX)
    d=dict(mode=a.mode,training=tr,cfg=cfg,eval=e,weights=weights,seconds=time.monotonic()-t)
    out.write_text(json.dumps(d,separators=(',',':'))+'\n');print('completed',a.mode,'seconds',d['seconds'],flush=True)

if __name__=='__main__':main()
