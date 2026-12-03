import os, json, random, hashlib, time, math, argparse, pathlib, platform, copy, re
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

DEMO = ">>> a = 2\n>>> b = a\n>>> print(b + 2)\n4\n>>> b = 3\n>>> a = b\n>>> a = 5\n>>> print(a + 1)\n6\n"

def bank(seed, n, lengths):
    rng=random.Random(seed); result=[]; seen=set()
    while len(result)<n:
        a,b,c=rng.sample(range(1,8),3)
        states=[{'x':a,'y':c},{'x':b,'y':c}]
        rows=[]; good=True; length=rng.choice(lengths)
        for k in range(length):
            dst=rng.choice('xy'); src=rng.choice('xy'); delta=rng.choice([-2,-1,0,1,2])
            vals=[s[src]+delta for s in states]
            if any(v<0 or v>9 for v in vals): good=False; break
            line=f"{dst} = {src}" + (f" {'+' if delta>0 else '-'} {abs(delta)}" if delta else '')
            rows.append(line)
            for s,v in zip(states,vals):s[dst]=v
        if not good:continue
        dst=rng.choice('xy')
        pair=[]
        for v,s in zip([a,b],states):
            lines=[f'x = {v}',f'y = {c}',*rows,f'print({dst})']
            prompt=DEMO+''.join(f'>>> {l}\n' for l in lines)
            pair.append(dict(prompt=prompt,answer=s[dst],length=length))
        if pair[0]['prompt'] in seen or pair[1]['prompt'] in seen:continue
        seen.update(x['prompt'] for x in pair); result.append(pair)
    return result

class Adapter(nn.Module):
    def __init__(self, original, rank, generator):
        super().__init__(); self.original=original
        self.A=nn.Parameter(torch.randn(rank,original.in_features,generator=generator)*math.sqrt(1/original.in_features))
        self.B=nn.Parameter(torch.zeros(original.out_features,rank));self.capture=False;self.calls=[]
    def forward(self,x):
        a,b=self.A,self.B
        if self.capture:
            a,b=a.clone(),b.clone(); self.calls.append((a,b))
        return self.original(x)+F.linear(F.linear(x,a.to(x.dtype)),b.to(x.dtype))

def install(model):
    for p in model.parameters():p.requires_grad_(False)
    gen=torch.Generator(device='cpu').manual_seed(8467); mods=[]
    for l in model.model.layers:
        for attr in ('q_proj','v_proj'):
            mod=Adapter(getattr(l.self_attn,attr),4,gen).cuda()
            setattr(l.self_attn,attr,mod);mods.append(mod)
    return mods

def flat(values, template):
    return torch.cat([torch.zeros_like(t).flatten() if v is None else v.detach().float().flatten() for v,t in zip(values,template)])

def snap(mods):
    return {f'{i}.{k}':getattr(m,k).detach().cpu().clone() for i,m in enumerate(mods) for k in ['A','B']}

def restore(mods,s):
    with torch.no_grad():
        for i,m in enumerate(mods):
            for k in ['A','B']:getattr(m,k).copy_(s[f'{i}.{k}'])

def serialize_logits(logits, logp, labels, digitids, full):
    with torch.no_grad():
        a=logits.softmax(-1); p=logp.exp()
        q=a.gather(2,labels[:,None,None].expand(-1,4,1)).squeeze(2)
        mass=p*q
        return dict(logits=logits.detach().cpu().tolist(),exit_pdf=p.detach().cpu().tolist(),
                    q=q.detach().cpu().tolist(),mass=mass.detach().cpu().tolist(),
                    Q=mass.sum(-1).detach().cpu().tolist(),full_vocab=full)

def make_inputs(tokenizer, rows, digitids):
    seq=[tokenizer.encode(r['prompt'],add_special_tokens=False) for r in rows]
    for r,t in zip(rows,seq): assert tokenizer.encode(r['prompt']+str(r['answer']),add_special_tokens=False)==t+[digitids[r['answer']]]
    # Right padding; no pad positions used in readout, native causal masks.
    lengths=torch.tensor([len(x) for x in seq],device='cuda');maxlen=int(lengths.max())
    ids=torch.full((len(seq),maxlen),0,device='cuda',dtype=torch.long)
    for i,s in enumerate(seq):ids[i,:len(s)]=torch.tensor(s,device='cuda')
    mask=torch.arange(maxlen,device='cuda')[None,:]<lengths[:,None]
    y=torch.tensor([r['answer'] for r in rows],device='cuda')
    return ids,mask,lengths-1,y

def forward(model, inp, digitids, full=False):
    ids,mask,last,labels=inp
    out,states,gates=model.model(input_ids=ids,attention_mask=mask,use_cache=False)
    batch=torch.arange(len(ids),device='cuda')
    h=torch.stack([s[batch,last,:] for s in states],dim=1)
    g=torch.stack([g[batch,last,0] for g in gates],dim=1).float()
    hazard=F.logsigmoid(g[:,:3]); surv=F.logsigmoid(-g[:,:3])
    cumulative=F.pad(surv.cumsum(1),(1,0))
    lp=torch.cat((hazard+cumulative[:,:3],cumulative[:,3:]),1)
    lp=lp-lp.logsumexp(-1,keepdim=True)
    # Exact native LM head on depth readout. Full vocab only for diagnostic.
    if full:
        raw=model.lm_head(h).float()
        dl=raw[:,:,digitids]
        gold=torch.tensor(digitids,device='cuda')[labels]
        true=raw.gather(2,gold[:,None,None].expand(-1,4,1)).squeeze(-1)
        extra=dict(argmax=raw.argmax(-1).detach().cpu().tolist(),gold_id=gold.cpu().tolist(),
                   full_correct_prob=(true-raw.logsumexp(-1)).exp().detach().cpu().tolist())
    else:
        dl=F.linear(h,model.lm_head.weight[digitids]).float()
        extra=None
    return dl,lp,extra

def policy(logits,lp,arm):
    al=logits.log_softmax(-1)
    if arm=='joint':return al+lp[:,:,None]
    return al[:,3:4,:]

def stats(model, tok, rows, digitids, batchsize=8):
    result=[]
    with torch.no_grad():
        for i in range(0,len(rows),batchsize):
            inp=make_inputs(tok,rows[i:i+batchsize],digitids)
            l,p,f=forward(model,inp,digitids,full=True)
            result.append(serialize_logits(l,p,inp[-1],digitids,f))
    return result

def sample_group(joint, labels, u,arm):
    probs=joint.detach().float().exp().reshape(joint.shape[0],-1).cpu().numpy().astype(np.float64)
    probs/=probs.sum(1,keepdims=True)
    sample=np.array([np.searchsorted(np.cumsum(p),r).clip(0,len(p)-1) for p,r in zip(probs,u)])
    ds=sample//10 if arm=='joint' else np.full_like(sample,3); ans=sample%10
    rewards=(ans==labels.detach().cpu().numpy()[:,None]).astype(np.float32)
    adv=(rewards-rewards.mean(1,keepdims=True))/(rewards.std(1,keepdims=True)+1e-6)
    return ds,ans,rewards,adv

def sample_logp(logits,lp,ds,ans,arm):
    j=policy(logits,lp,arm)
    di=torch.tensor(ds if arm=='joint' else np.zeros_like(ds),device='cuda')
    ai=torch.tensor(ans,device='cuda')
    ri=torch.arange(j.shape[0],device='cuda')[:,None]
    return j[ri,di,ai]

def audit(model,tok,mods,params,digitids,record,rows,arm,state,optstate):
    restore(mods,state)
    for m in mods: m.capture=True;m.calls=[]
    inp=make_inputs(tok,rows,digitids)
    logits,lp,_=forward(model,inp,digitids,True)
    labels=inp[-1];al=logits.log_softmax(-1)
    ds=np.array(record['depth']);ans=np.array(record['answers']);adv=torch.tensor(record['adv'],device='cuda')
    # Largest alternate conditional correctness drop with q>=.5, correct positive
    pre=np.array(record['before']['q']);post=np.array(record['after']['q'])
    candidates=[]
    for i in range(len(rows)):
        for j in range(ds.shape[1]):
            if record['adv'][i][j] <=0 or ans[i,j]!=int(labels[i]):continue
            d=int(ds[i,j])
            for e in range(4):
                if e!=d:candidates.append((pre[i,e]>=.5,pre[i,e]-post[i,e],i,j,e))
    if not candidates:
        for m in mods:m.capture=False;m.calls=[]
        return dict(status='no positive success')
    qualifies,drop,i,j,e=max(candidates)
    d=int(ds[i,j]); y=int(labels[i])
    selected=sample_logp(logits,lp,ds,ans,arm)
    full_obj=(selected*adv).mean()
    root_obj=(selected[i]*adv[i]).sum()/selected.numel()
    token_obj=selected[i,j]*adv[i,j]/selected.numel()
    target=al[i,e,y]; source=selected[i,j]
    q=(al.exp().gather(2,labels[:,None,None].expand(-1,4,1)).squeeze(2))
    Q=(q*lp.exp()).sum(1) if arm=='joint' else q[:,3]
    def grad(z,which=params):return torch.autograd.grad(z,which,allow_unused=True,retain_graph=True)
    wg=flat(grad(target),params);vg=flat(grad(source),params)
    replay_pre=serialize_logits(logits,lp,labels,digitids,None)
    pre_max_delta=float(np.max(np.abs(np.array(replay_pre['logits'])-np.array(record['before']['logits']))))
    replay_loss=float(-full_obj.detach())
    projection_grads={}
    projections={}
    for name,expression in [('selected_positive',token_obj),('root',root_obj),('entire_batch',full_obj),('exact_expected_root',Q[i]),('exact_expected_batch',Q.mean())]:
        rawg=grad(expression);projection_grads[name]=[v.detach().clone() if v is not None else None for v in rawg]
        objg=flat(rawg,params)
        projections[name]=dict(dot_alternate_logq=float(torch.dot(objg,wg)),dot_source_logscore=float(torch.dot(objg,vg)),norm=float(objg.norm()))
    def occurrences(z):
        copies=[x for m in mods for call in m.calls for x in call]
        assert all(len(m.calls)==4 for m in mods)
        vals=grad(z,copies);arr=[]
        for t in range(4):
            vv=[];cc=[]
            for idx,m in enumerate(mods):
                off=idx*8+t*2;vv.extend(vals[off:off+2]);cc.extend(copies[off:off+2])
            arr.append(flat(vv,cc))
        return torch.stack(arr)
    vs=occurrences(source);ws=occurrences(target)
    mat=vs @ ws.T
    src_err=(vs.sum(0)-vg).norm()/(vg.norm()+1e-12)
    dst_err=(ws.sum(0)-wg).norm()/(wg.norm()+1e-12)
    for m in mods:m.capture=False;m.calls=[]
    # Recreate Adam from exact preupdate moments for full, source-only, exact root and zero-current gradient diagnostics.
    adam_comparison={}
    for variant in ('entire_batch','selected_positive','exact_expected_root','zero_current'):
        restore(mods,state)
        optimizer=torch.optim.AdamW(params,lr=.0001,weight_decay=0)
        optimizer.load_state_dict(copy.deepcopy(optstate))
        optimizer.zero_grad(set_to_none=True)
        vector=projection_grads['entire_batch'] if variant=='zero_current' else projection_grads[variant]
        for p,g in zip(params,vector):
            p.grad=None if g is None else (torch.zeros_like(g) if variant=='zero_current' else -g.clone())
        optimizer.step()
        with torch.no_grad():
            newl,newlp,_=forward(model,inp,digitids,True)
            rec=serialize_logits(newl,newlp,labels,digitids,None)
            native=sample_logp(newl,newlp,ds,ans,arm)
            adam_comparison[variant]=dict(q=rec['q'][i],Q=rec['Q'][i],native_sample_logscore=float(native[i,j]),
                 actual_post_logit_max_delta=float(np.max(np.abs(np.array(rec['logits'])-np.array(record['after']['logits'])))))
    restore(mods,state)
    return dict(status='complete',criterion='max pre q>=.5 then alternate q drop',qualified=bool(qualifies),
        row=i,sample=j,source_depth=d+1,target_depth=e+1,answer=y,advantage=float(adv[i,j]),
        q_pre=pre[i].tolist(),q_post=post[i].tolist(),drop=float(drop),
        source_logscore=float(source),target_logq=float(target),matrix=mat.cpu().tolist(),
        diag=float(mat.diag().sum()),offdiag=float(mat.sum()-mat.diag().sum()),all=float(mat.sum()),
        tied_dot=float(torch.dot(vg,wg)),src_relative_numerical_residual=float(src_err),
        replay_pre_logit_max_delta=pre_max_delta,replay_loss=replay_loss,actual_loss=record['loss'],adam=adam_comparison,
        dst_relative_numerical_residual=float(dst_err),projections=projections,prompt=rows[i])

def main():
    p=argparse.ArgumentParser();p.add_argument('--model',required=True);p.add_argument('--out',required=True);args=p.parse_args()
    st=time.monotonic(); torch.manual_seed(3407)
    tok=AutoTokenizer.from_pretrained(args.model,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(args.model,local_files_only=True,trust_remote_code=True,
          torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    assert model.model.total_ut_steps==4
    digitids=[tok.encode(str(i),add_special_tokens=False) for i in range(10)]
    assert all(len(x)==1 for x in digitids);digitids=[x[0] for x in digitids]
    flatten=lambda bank:[r for pair in bank for r in pair]
    disc=flatten(bank(8501,48,range(2,7)))
    train=[pair[i%2] for i,pair in enumerate(bank(8502,32,range(3,7)))]
    held=flatten(bank(8503,40,range(2,7)))
    ood=flatten(bank(8504,24,range(8,13)))
    all_rows=disc+train+held+ood
    # Independent parser over rendered programs (not state generation), no eval of arbitrary code.
    for row in all_rows:
        program=row['prompt'][len(DEMO):].splitlines()
        env={}
        for line in program[:-1]:
            m=re.fullmatch(r'>>> ([xy]) = ([xy0-9])(?: ([+-]) ([12]))?',line)
            assert m is not None
            lhs,rhs,sign,step=m.groups();val=int(rhs) if rhs.isdigit() else env[rhs]
            env[lhs]=val+((1 if sign=='+' else -1)*int(step) if sign else 0)
        assert env[re.fullmatch(r'>>> print\(([xy])\)',program[-1]).group(1)]==row['answer']
    assert len({r['prompt'] for r in all_rows})==len(all_rows)
    public=dict(pairs_discovery=disc,train=train,heldout=held,ood=ood)
    result=dict(metadata=dict(torch=torch.__version__,transformers=transformers.__version__,python=platform.python_version(),
               device=torch.cuda.get_device_name(),hostname=platform.node(),slurm=os.environ.get('SLURM_JOB_ID'),
               rows_sha256=hashlib.sha256(json.dumps(public,sort_keys=True).encode()).hexdigest(),digits=digitids,
               model_args=dict(dtype='bfloat16',attn='eager',loops=4,rank=4,rank_scale=1.0,lr=.0001)),
               data=public)
    out=pathlib.Path(args.out)
    def save():out.write_text(json.dumps(result,allow_nan=False)+'\n')
    with torch.no_grad():
        inp=make_inputs(tok,disc[:2],digitids);l,lp,full=forward(model,inp,digitids,True)
        forced=model(input_ids=inp[0],attention_mask=inp[1],use_cache=False,exit_at_step=3).logits
        native=model(input_ids=inp[0],attention_mask=inp[1],use_cache=False).logits
        rr=torch.arange(2,device='cuda')
        fl=forced[rr,inp[2]][:,digitids].float();nl=native[rr,inp[2]][:,digitids].float()
        result['metadata']['forced4_delta']=float((fl-l[:,3]).abs().max())
        result['metadata']['default_vs_fourth_delta']=float((nl-l[:,3]).abs().max())
        assert result['metadata']['forced4_delta']<.2
    result['discovery']=stats(model,tok,disc,digitids)
    result['frozen_held']=stats(model,tok,held,digitids)
    result['frozen_ood']=stats(model,tok,ood,digitids)
    dp=np.array([v for b in result['discovery'] for v in b['exit_pdf']]);dq=np.array([v for b in result['discovery'] for v in b['q']])
    result['frozen_qualification']=dict(alternate_count=int(((dq.max(1)>=.75)&(dq.min(1)<.3)).sum()),rare_correct_exit_count=int(((dp<.05)&(dq>=.75)).sum()),mean_exit_pdf=dp.mean(0).tolist(),mean_q=dq.mean(0).tolist())
    save(); print('discovery',result['frozen_qualification'],flush=True)
    mods=install(model);params=[x for m in mods for x in (m.A,m.B)];initial=snap(mods)
    result['metadata']['adapter_param_count']=sum(p.numel() for p in params)
    result['arms']={}
    for arm in ('fixed','joint'):
        restore(mods,initial); opt=torch.optim.AdamW(params,lr=.0001,weight_decay=0)
        uniform=np.random.default_rng(9812)
        arm_result=dict(updates=[]);result['arms'][arm]=arm_result
        before_states=[];optstates=[]
        for t in range(4):
            rows=train[t*8:(t+1)*8];inp=make_inputs(tok,rows,digitids); before_states.append(snap(mods));optstates.append(copy.deepcopy(opt.state_dict()))
            # Full-vocab head exactly used both for sampling and backward, no reduced head numerical mismatch.
            logits,lp,extra=forward(model,inp,digitids,True)
            before=serialize_logits(logits,lp,inp[-1],digitids,extra)
            d,a,r,adv=sample_group(policy(logits,lp,arm),inp[-1],uniform.random((8,8)),arm)
            chosen=sample_logp(logits,lp,d,a,arm);adv_t=torch.tensor(adv,device='cuda')
            loss=-(chosen*adv_t).mean()
            opt.zero_grad(set_to_none=True)
            if np.any(adv):
                loss.backward();opt.step()
            gn=sum(float(p.grad.float().square().sum()) for p in params if p.grad is not None)**.5
            with torch.no_grad():
                l2,p2,f2=forward(model,inp,digitids,True);after=serialize_logits(l2,p2,inp[-1],digitids,f2)
            record=dict(t=t,before=before,after=after,depth=d.tolist(),answers=a.tolist(),rewards=r.tolist(),adv=adv.tolist(),
                        loss=float(loss),gradnorm=gn,uniform_stream_seed=9812,
                        mixed_groups=int((r.std(1)>0).sum()))
            arm_result['updates'].append(record);save()
            print(arm,t,record['mixed_groups'],r.mean(),gn,flush=True)
            del logits,lp,chosen,loss
        final=snap(mods);torch.save(dict(initial=initial,preupdates=before_states,final=final,optimizer_preupdates=optstates),out.parent/f'{arm}_adapters.pt')
        arm_result['held']=stats(model,tok,held,digitids);arm_result['ood']=stats(model,tok,ood,digitids)
        # Deterministic witness selection across updates; score uses only actual train outcomes.
        candidates=[]
        for t,record in enumerate(arm_result['updates']):
            pre=np.array(record['before']['q']);post=np.array(record['after']['q'])
            ds=np.array(record['depth']);adv=np.array(record['adv']);r=np.array(record['rewards'])
            for i,j in zip(*np.where((adv>0)&(r>0))):
                for e in range(4):
                    if e!=ds[i,j]:candidates.append((pre[i,e]>=.5,pre[i,e]-post[i,e],t))
        if candidates and arm=='joint':
            t=max(candidates)[2]
            arm_result['witness_update']=t
            # Full vocab exact matching; use same logits extraction in audit.
            arm_result['witness']=audit(model,tok,mods,params,digitids,arm_result['updates'][t],train[t*8:(t+1)*8],arm,before_states[t],optstates[t])
            restore(mods,final)
        save()
    result['metadata']['wall_s']=time.monotonic()-st;result['metadata']['peak_cuda_bytes']=torch.cuda.max_memory_allocated()
    save()
if __name__=='__main__':main()
