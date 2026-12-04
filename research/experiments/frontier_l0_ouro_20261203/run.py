import argparse, json, random, time, pathlib, platform, math
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

DEMO = 'Find the result of the arithmetic expression, then change it as directed.\n2 + 1 = ?\nAdd 1 to that result.\nFinal answer: 4\n5 - 1 = ?\nSubtract 2 from that result.\nFinal answer: 2\n'

def panel(seed, n, depth):
    rng=random.Random(seed); rows=[]; seen=set()
    while len(rows)<n:
        base=rng.randrange(2,8)
        other=rng.choice([v for v in range(2,8) if v!=base])
        histories=[]
        for m in [base,base,other]:
            while True:
                start=rng.randrange(2,8); steps=[rng.choice([-1,1]) for _ in range(depth-1)]
                v=start
                for step in steps:v+=step
                last=m-v
                if last not in [-2,-1,1,2]:continue
                if min([start+sum(steps[:i]) for i in range(depth)])<0 or max([start+sum(steps[:i]) for i in range(depth)])>9:continue
                expr=str(start)+''.join(f' {"+" if s>0 else "-"} {abs(s)}' for s in steps+[last]);
                if expr not in histories:break
            histories.append(expr)
        key=tuple(histories)
        if key in seen:continue
        seen.add(key)
        rows.append(dict(mid=[base,base,other],expr=histories, suffix=[1,-1], depth=depth))
    return rows

def outcome(tok, logits, gold):
    x=logits.float(); pred=int(x.argmax().item()); txt=tok.decode([pred]); exact=txt.strip()==str(gold)
    gold_ids=[i for i in [tok.encode(str(gold),add_special_tokens=False),tok.encode(' '+str(gold),add_special_tokens=False)] if len(i)==1 and tok.decode(i).strip()==str(gold)]
    gold_ids=sorted(set(i[0] for i in gold_ids)); p=float(x.softmax(-1)[gold_ids].sum())
    return dict(id=pred,text=txt,exact=exact,p=p,gold=gold)

def run(args):
    started=time.time(); tok=AutoTokenizer.from_pretrained(args.model,trust_remote_code=True)
    model=AutoModelForCausalLM.from_pretrained(args.model,trust_remote_code=True,torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval(); model.requires_grad_(False)
    def forward(ids,pos,patch=None,age=1,stock=False):
        calls=0
        def hook(mod,inp,out):
            nonlocal calls
            cur=calls; calls+=1
            if cur==age and patch is not None:
                out=out.clone(); out[torch.arange(len(ids),device='cuda'),pos]=patch
            return out
        h=model.model.norm.register_forward_hook(hook)
        try:
            if stock:
                out=model(input_ids=ids,attention_mask=torch.ones_like(ids),use_cache=False,logits_to_keep=1); return out.logits
            _,states,gates=model.model(input_ids=ids,attention_mask=torch.ones_like(ids),use_cache=False)
        finally:h.remove()
        assert calls==4, calls
        ix=torch.arange(len(ids),device='cuda'); z=states[age][ix,pos]; logits=model.lm_head(states[-1][:,-1]).float(); bridge=model.lm_head(z).float()
        return logits,bridge,z
    def encode(family):
        ids=[]; poses=[]; targets=[]
        for expr,m in zip(family['expr'],family['mid']):
            prefix=DEMO+expr+' ='; p=tok.encode(prefix,add_special_tokens=False)
            for delta in family['suffix']:
                text=prefix+' ?\n'+('Add +1 to' if delta>0 else 'Add -1 to')+' that result.\nFinal answer:'
                t=tok.encode(text,add_special_tokens=False)
                assert t[:len(p)]==p,(p,t)
                ids.append(t); poses.append(len(p)-1); targets.append(m+delta)
        assert len(set(map(len,ids)))==1 and len(set(poses))==1,(list(map(len,ids)),poses)
        return torch.tensor(ids,device='cuda'),torch.tensor(poses,device='cuda'),targets
    output=dict(plan='native full vocab',seed=[47021,47022],family_count=32,loop_age=2,loops=4,device=torch.cuda.get_device_name(),torch=torch.__version__,python=platform.python_version(),panels=[])
    cache=[]
    with torch.inference_mode():
        # Pad free within matched family. Each batch includes all paired histories and suffix contexts.
        for seed,depth in [(47021,2),(47022,8)]:
            res=[]; samples=[]
            for family in panel(seed,32,depth):
                ids,pos,gold=encode(family); l,b,z=forward(ids,pos)
                causal=float((z[::2]-z[1::2]).abs().max()); rec=dict(family=family,ids=ids.tolist(),marker=pos.tolist(),native=[outcome(tok,v,y) for v,y in zip(l,gold)],marker_pred=[outcome(tok,v,m) for v,m in zip(b,[m for m in family['mid'] for _ in range(2)])],causal_max=causal,token_layers=int(ids.numel()*24*4))
                if not samples and not cache:
                    stock=forward(ids,pos,stock=True); rec['stock_argmax_equal']=bool(torch.equal(stock[:,-1].argmax(-1),l.argmax(-1))); rec['stock_max_abs']=float((stock[:,-1].float()-l).abs().max()); assert rec['stock_argmax_equal']
                assert causal <= .05,causal
                samples.append((ids,pos,gold,l,b,z));res.append(rec)
            acc=sum(v['exact'] for r in res for v in r['native'])/(6*len(res)); output['panels'].append(dict(depth=depth,native_exact=acc,rows=res)); cache.append(samples); print('qualification',depth,acc,flush=True)
        output['qualified']=all(p['native_exact']>=.8 for p in output['panels'])
        pathlib.Path(args.out).write_text(json.dumps(output,indent=2))
        if output['qualified']:
            emb=model.get_input_embeddings().weight
            def normed(x,z):return (x.float()*z.float().norm(dim=-1,keepdim=True)/x.float().norm(dim=-1,keepdim=True).clamp_min(1e-12)).to(z.dtype)
            for pp,samples in zip(output['panels'],cache):
                for rec,(ids,pos,gold,l,b,z) in zip(pp['rows'],samples):
                    # Within full prompts, swap matching age/slot. A/B same semantics, C different.
                    same_idx=torch.tensor([2,3,0,1,4,5],device='cuda'); diff_idx=torch.tensor([4,5,4,5,0,1],device='cuda'); wrong_gold=[gold[i] for i in diff_idx.tolist()]
                    hard=emb[b.argmax(-1)]; soft=(b.softmax(-1) @ emb.float()).to(z.dtype)
                    arms={'noop':z,'same':z[same_idx], 'same_norm':normed(z[same_idx],z),'different':z[diff_idx],'different_norm':normed(z[diff_idx],z),'hard_norm':normed(hard,z),'soft_norm':normed(soft,z)}
                    rec['arms']={}
                    for name,patch in arms.items():
                        logits,_,_=forward(ids,pos,patch)
                        rec['arms'][name]=dict(factual=[outcome(tok,v,y) for v,y in zip(logits,gold)],counterfactual=[outcome(tok,v,y) for v,y in zip(logits,wrong_gold)],maxdiff=float((logits-l).abs().max()),token_layers=int(ids.numel()*24*4))
                    assert rec['arms']['noop']['maxdiff']==0
                pathlib.Path(args.out).write_text(json.dumps(output,indent=2))
            for pp in output['panels']:
                rows=pp['rows']; names=list(rows[0]['arms']); denom=6*len(rows)
                pp['arms_summary']={name:{'factual_exact':sum(v['exact'] for r in rows for v in r['arms'][name]['factual'])/denom,'counterfactual_exact':sum(v['exact'] for r in rows for v in r['arms'][name]['counterfactual'])/denom} for name in names}
                eligible=[(r,j) for r in rows for j in [0,2,4] if not any(v['exact'] for v in r['marker_pred'][j:j+2]) and all(v['exact'] for v in r['native'][j:j+2])]
                eligible_families=sum(any(r is q for q,j in eligible) for r in rows)
                rescue=[(r,j) for r,j in eligible if not any(v['exact'] for v in r['arms']['hard_norm']['factual'][j:j+2]) and all(v['exact'] for v in r['arms']['soft_norm']['factual'][j:j+2])]
                pp['l0c']={'eligible_histories':len(eligible),'eligible_families':eligible_families,'soft_both_hard_neither_histories':len(rescue),'soft_both_hard_neither_families':sum(any(r is q for q,j in rescue) for r in rows)}
    output['elapsed']=time.time()-started;output['peak_gpu']=torch.cuda.max_memory_allocated();pathlib.Path(args.out).write_text(json.dumps(output,indent=2)); print('done',output['qualified'],output['elapsed'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--model',required=True);p.add_argument('--out',required=True);run(p.parse_args())
