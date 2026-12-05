import argparse,ast,collections,json,pathlib,random,re,time,hashlib
import torch
from transformers import AutoTokenizer,AutoModelForCausalLM
P=pathlib.Path(__file__).parent
def truth(expr):
    assert expr.endswith(' is');n=ast.parse(expr[:-3],mode='eval').body
    def go(t):
        if isinstance(t,ast.Constant) and type(t.value)==bool:return t.value
        if isinstance(t,ast.UnaryOp) and isinstance(t.op,ast.Not): return not go(t.operand)
        if isinstance(t,ast.BoolOp) and isinstance(t.op,(ast.And,ast.Or)):return (all if isinstance(t.op,ast.And) else any)(map(go,t.values))
        raise ValueError(ast.dump(t))
    return str(go(n))
def construct(tok):
    rng=random.Random(604512);rows=[];fit=[]
    src=json.loads((P/'official_boolean_expressions.json').read_text())['examples'];rng.shuffle(src)
    demos=src[:3];src=src[3:];assert all(truth(d['input'])==d['target'] for d in demos)
    prefix='\n\n'.join('Q: '+d['input']+'\nA: '+d['target'] for d in demos)+'\n\n'
    def bprompt(s):return prefix+'Q: '+s+'\nA:'
    aprefix='Q: 3 + 5 = ?\n(A) 8\n(B) 9\nA: A\n\nQ: 12 - 4 = ?\n(A) 9\n(B) 8\nA: B\n\nQ: 4 * 3 = ?\n(A) 12\n(B) 7\nA: A\n\n'
    def aprompt(s,v):return aprefix+'Q: '+s+' = ?\n(A) '+str(v[0])+'\n(B) '+str(v[1])+'\nA:'
    def align(p,q):
        a=tok.encode(p,add_special_tokens=True);b=tok.encode(q,add_special_tokens=True)
        return a,b,len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1
    def rec(f,p,q,g,h):
        a,b,ok=align(p,q)
        return dict(family=f,prompt=p,edited_prompt=q,ids=a,edited_ids=b,gold=g,edited_gold=h,changed=g!=h) if ok else None
    ct=collections.Counter()
    used=set(d['input'] for d in demos)
    for d in src:
        s=d['input'];g=truth(s);assert g==d['target']
        opt=list(re.finditer(r'\b(?:True|False)\b',s));rng.shuffle(opt)
        for match in opt:
            q=s[:match.start()]+('True' if match.group()=='False' else 'False')+s[match.end():];h=truth(q);key=(g!=h,g)
            if s in used or q in used or ct[key]>=6:continue
            r=rec('boolean',bprompt(s),bprompt(q),g,h)
            if not r:continue
            used.update([s,q]);ct[key]+=1;rows.append(r);break
        if len(rows)>=24:break
    assert len(rows)==24,ct
    for d in src:
        if d['input'] not in used:
            fit.append(tok.encode(bprompt(d['input']),add_special_tokens=True))
        if len(fit)==8:break
    ct=collections.Counter();seen=set()
    while sum(ct.values())<24:
        a,b,c=(rng.randrange(2,12) for _ in range(3))
        b2=rng.choice([x for x in range(2,12) if x!=b]);u=a+b*c;v=a+b2*c
        key=rng.choice(['A','B'])
        if ct[key]>=12:continue
        vals=[u,v] if key=='A' else [v,u];s=f'{a} + {b} * {c}';q=f'{a} + {b2} * {c}'
        if s in seen or q in seen:continue
        r=rec('arithmetic',aprompt(s,vals),aprompt(q,vals),key,'B' if key=='A' else 'A')
        if r:
            seen.update([s,q]);ct[key]+=1;rows.append(r)
    return rows,fit
def run(a):
    st=time.monotonic();torch.set_num_threads(4);torch.manual_seed(604512)
    tok=AutoTokenizer.from_pretrained(a.model,trust_remote_code=True)
    rs,fit=construct(tok);print('bank',len(rs),flush=True)
    cfg=dict(model=a.model,revision='bb6621b65e90b6a4b9b29ef88dc83866d450470c',seed=604512,torch=torch.__version__,device=torch.cuda.get_device_name())
    m=AutoModelForCausalLM.from_pretrained(a.model,trust_remote_code=True,torch_dtype=torch.bfloat16).cuda().eval();m.requires_grad_(False)
    work=collections.Counter(); out=dict(config=cfg,rows=rs,fit=fit,parity={},results=[])
    choice_ids={}
    for choices in [('True','False'),('A','B')]:
        for q in choices:
            t=tok.encode(' '+q,add_special_tokens=False)
            assert len(t)==1,(q,t)
            choice_ids[q]=t[0]
    out['choice_ids']=choice_ids
    def save():
        out['wall']=time.monotonic()-st;out['work']=dict(work);out['peak_gpu_bytes']=torch.cuda.max_memory_allocated()
        pathlib.Path(a.out).write_text(json.dumps(out,indent=2))
    def pad(vals):
        n=max(map(len,vals));ids=torch.full((len(vals),n),tok.pad_token_id,dtype=torch.long,device='cuda')
        for i,v in enumerate(vals):ids[i,:len(v)]=torch.tensor(v,device='cuda')
        return ids,torch.tensor([len(v)-1 for v in vals],device='cuda')
    def prelude(ids,tag):
        # Match native forward exactly; embed_inputs() has a different prepared-mask call.
        e=m.transformer.wte(ids)*m.emb_scale
        b=torch.tensor(-1,device='cpu',dtype=torch.long);f=m.freqs_cis[:,:ids.shape[1]]
        for block in m.transformer.prelude:
            b+=1;e=block(e,f,b,None,None)
        work[tag+'_prelude_token_layers']+=ids.numel()*2
        return e,b
    def adv(e,h,b,first,times,ends,tag):
        states={};scores={};cur=first;b=b.clone()
        for j in range(1,max(times)+1):
            h,b,cur=m.iterate_one_step(e,h,block_idx=b,current_step=cur)
            work[tag+'_recurrent_token_layers']+=e.shape[0]*e.shape[1]*4
            if j in times:
                ll=m.predict_from_latents(h).logits[torch.arange(len(ends),device='cuda'),ends].float()
                work[tag+'_coda_token_layers']+=e.shape[0]*e.shape[1]*2
                states[j]=h.clone();scores[j]=ll
        return states,scores
    def score(log,row,g):
        ids=[choice_ids[g],choice_ids[next(x for x in (('True','False') if row['family']=='boolean' else ('A','B')) if x!=g)]]
        p=log.softmax(-1);v=int(log.argmax())
        return {'pred_token':v,'pred_text':tok.decode([v]),'full_exact':v==ids[0],'choice_exact':float(log[ids[0]])>float(log[ids[1]]),'margin':float(log[ids[0]]-log[ids[1]]),'prob_gold':float(p[ids[0]]),'state':None}
    ages=[8,32,64];times=[1,4,8,16,32,64]
    with torch.inference_mode():
        ids,ends=pad([rs[0]['ids'],rs[1]['ids']]);e,b=prelude(ids,'parity')
        torch.manual_seed(604513);h=m.initialize_state(e)
        states,sc=adv(e,h,b,0,[8],ends,'parity')
        native=m(input_ids=ids,input_states=h,num_steps=8,use_cache=False)
        diff=float((native.logits[torch.arange(2,device='cuda'),ends]-sc[8]).abs().max())
        out['parity']={'logit_max_abs':diff,'argmax_equal':bool(torch.equal(native.logits[torch.arange(2,device='cuda'),ends].argmax(-1),sc[8].argmax(-1)))}
        work['parity_stock_token_layers']+=ids.numel()*(2+8*4+2)
        assert out['parity']['argmax_equal'] and diff<.10,out['parity']
        # Training-independent source-only mean/scale fit as locked, no outcome data.
        ids,ends=pad(fit);e,b=prelude(ids,'fit');torch.manual_seed(604514);h=m.initialize_state(e)
        fs,_=adv(e,h,b,0,ages,ends,'fit')
        ix=torch.arange(len(ends),device='cuda'); stats={}
        for age,h in fs.items():
            v=h[ix,ends].float()
            stats[age]=(v.mean(0),v.std(0,unbiased=False).square().mean().sqrt())
        out['fit_state_stats']={str(age):{'mean_norm':float(v[0].norm()),'residual_rms':float(v[1])} for age,v in stats.items()}
        for off in range(0,len(rs),a.batch):
            batch=rs[off:off+a.batch];oldids,ends=pad([r['ids'] for r in batch]);newids,ne=pad([r['edited_ids'] for r in batch]);assert torch.equal(ends,ne)
            e,b=prelude(oldids,'native');f,c=prelude(newids,'native');assert b==c
            torch.manual_seed(604601+off);h=m.initialize_state(e)
            os,ol=adv(e,h,b,0,ages+ [128],ends,'native_old')
            ns,nl=adv(f,h,b,0,sorted(set(times+ages+[128])),ends,'native_new')
            rr=[dict(index=off+i,native_old={str(t):score(x[i],r,r['gold']) for t,x in ol.items()},native_new={str(t):score(x[i],r,r['edited_gold']) for t,x in nl.items()},arms={}) for i,r in enumerate(batch)]
            # Continue only genuine qualified pairs; process all rows if at least one changed pair is qualified.
            for age in ages:
                # Include all rows, avoid intervention selection based on outcomes.
                init=os[age]
                # Fit statistics only from held-out original prompts and predeclared final-position role.
                corrected=init.float().clone();v=corrected[ix[:len(batch)] if len(batch)<=len(ix) else torch.arange(len(batch),device='cuda'),ends]
                corrected[torch.arange(len(batch),device='cuda'),ends]=(v-stats[age][0])*(stats[8][1]/stats[age][1])+stats[8][0]
                for tag,emb,start in [('new_recall',f,init),('old_recall',e,init),('zero_recall',torch.zeros_like(f),init),('coordinate',f,corrected.to(init.dtype))]:
                    ss,ll=adv(emb,start,b+4*age,age,times,ends,tag)
                    for i,r in enumerate(batch):
                        rr[i]['arms'][f'{age}_{tag}']={str(t):score(x[i],r,r['edited_gold']) for t,x in ll.items()}
                        for t,h2 in ss.items():
                            a0=h2[i,ends[i]].float();b0=init[i,ends[i]].float()
                            rr[i]['arms'][f'{age}_{tag}'][str(t)]['state']={'rms':float(a0.square().mean().sqrt()),'dist_from_start_rms':float((a0-b0).square().mean().sqrt()),'dist_from_native_new_same_total_if_available':float((a0-ns[age+t][i,ends[i]].float()).square().mean().sqrt()) if age+t in ns else None}
                # Exact deterministic native old continuation check at matched total age.
                for t in times:
                    if age+t in ol:
                        for i,r in enumerate(batch):
                            expected=int(ol[age+t][i].argmax())
                            observed=rr[i]['arms'][f'{age}_old_recall'][str(t)]['pred_token']
                            assert expected==observed,(age,t,expected,observed)
            out['results'].extend(rr);save()
            print('finished',off+len(batch),'/',len(rs),flush=True)
    save()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--model',required=True);p.add_argument('--out',required=True);p.add_argument('--batch',type=int,default=4);run(p.parse_args())
