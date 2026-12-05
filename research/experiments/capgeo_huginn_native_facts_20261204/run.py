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
    facts=[("France","Paris"),("Germany","Berlin"),("Italy","Rome"),("Spain","Madrid"),("Portugal","Lisbon"),("Austria","Vienna"),("Poland","Warsaw"),("Greece","Athens"),("Sweden","Stockholm"),("Norway","Oslo"),("Finland","Helsinki"),("Denmark","Copenhagen"),("Russia","Moscow"),("China","Beijing"),("Japan","Tokyo"),("Thailand","Bangkok"),("Canada","Ottawa"),("Egypt","Cairo"),("Ireland","Dublin"),("Argentina","Buenos Aires"),("Brazil","Brasilia"),("Chile","Santiago"),("Mexico","Mexico City"),("Peru","Lima"),("Colombia","Bogota"),("Cuba","Havana"),("Japan","Tokyo"),("Hungary","Budapest"),("Belgium","Brussels"),("Serbia","Belgrade"),("Romania","Bucharest"),("Bulgaria","Sofia"),("Ukraine","Kyiv"),("Kenya","Nairobi"),("Ethiopia","Addis Ababa"),("Vietnam","Hanoi"),("Indonesia","Jakarta"),("Turkey","Ankara"),("Iran","Tehran"),("Iraq","Baghdad"),("Israel","Jerusalem"),("Jordan","Amman"),("Lebanon","Beirut"),("Malaysia","Kuala Lumpur"),("Australia","Canberra"),("India","New Delhi"),("Pakistan","Islamabad"),("Bangladesh","Dhaka"),("Nepal","Kathmandu"),("Nigeria","Abuja"),("Morocco","Rabat"),("Tunisia","Tunis"),("Algeria","Algiers")]
    facts=[x for x in facts if x[0] not in {"Israel","Indonesia","Malaysia","Ukraine","Brazil"}]
    chem=[("hydrogen","H"),("helium","He"),("lithium","Li"),("beryllium","Be"),("boron","B"),("carbon","C"),("nitrogen","N"),("oxygen","O"),("fluorine","F"),("neon","Ne"),("sodium","Na"),("magnesium","Mg"),("aluminium","Al"),("silicon","Si"),("phosphorus","P"),("sulfur","S"),("chlorine","Cl"),("argon","Ar"),("potassium","K"),("calcium","Ca"),("iron","Fe"),("copper","Cu"),("zinc","Zn"),("silver","Ag"),("gold","Au"),("mercury","Hg"),("lead","Pb"),("tin","Sn")]
    def prompt(relation,subject):return ("The capital of " if relation=="capital" else "The chemical symbol for ")+subject+" is"
    rows=[];fit=[];fams={}
    for relation,fact in [('capital',facts),('chemical_symbol',chem)]:
        fs=[]
        for c,v in fact:
            ids=tok.encode(prompt(relation,c),add_special_tokens=True);a=tok.encode(" "+v,add_special_tokens=False)
            if len(a)==1 and (c,v) not in [(x[0],x[1]) for x in fs]:fs.append((c,v,ids,a[0]))
        fams[relation]=fs
    used=set()
    for relation,quota in [('capital',5),('chemical_symbol',7)]:
        pending=fams[relation].copy();pairs=[]
        while pending and len(pairs)<quota:
            a=pending.pop(0);k=next((i for i,b in enumerate(pending) if len(a[2])==len(b[2]) and sum(x!=y for x,y in zip(a[2],b[2]))==1),None)
            if k is not None:pairs.append((a,pending.pop(k)))
        assert len(pairs)==quota,(relation,len(pairs))
        for a,b in pairs:
            used|={(relation,a[0]),(relation,b[0])}
            for q,w in [(a,b),(b,a)]:
                rows.append(dict(family=relation,prompt=prompt(relation,q[0]),edited_prompt=prompt(relation,w[0]),ids=q[2],edited_ids=w[2],gold=q[1],edited_gold=w[1],gold_id=q[3],edited_gold_id=w[3],changed=True))
    # Unchanged-target control: one discourse token changes, actual fact unchanged.
    for relation,fs in fams.items():
      for c,v,_,gold in fs:
       base=prompt(relation,c);base=base[0].lower()+base[1:]
       for p,q in [("Indeed, ","Surely, "),("Today, ","Currently, "),("Yes, ","Well, ")]:
        pp=p+base;qq=q+base;ids=tok.encode(pp,add_special_tokens=True);ii=tok.encode(qq,add_special_tokens=True)
        if len(ids)==len(ii) and sum(a!=b for a,b in zip(ids,ii))==1:
         rows.append(dict(family="control",prompt=pp,edited_prompt=qq,ids=ids,edited_ids=ii,gold=v,edited_gold=v,gold_id=gold,edited_gold_id=gold,changed=False));used.add((relation,c));break
       if len(rows)==36:break
      if len(rows)==36:break
    assert len(rows)==36,len(rows)
    # Fit has no answer label and uses disjoint prompt subjects, even multi-token outputs.
    fc=[prompt('capital',x[0]) for x in facts if ('capital',x[0]) not in used][:8]
    fit=[tok.encode(x,add_special_tokens=True) for x in fc];assert len(fit)==8
    return rows,fit
def run(a):
    st=time.monotonic();torch.set_num_threads(4);torch.manual_seed(604512)
    tok=AutoTokenizer.from_pretrained(a.model,trust_remote_code=True)
    rs,fit=construct(tok);print('bank',len(rs),flush=True)
    cfg=dict(model=a.model,revision='bb6621b65e90b6a4b9b29ef88dc83866d450470c',seed=604512,torch=torch.__version__,device=torch.cuda.get_device_name())
    m=AutoModelForCausalLM.from_pretrained(a.model,trust_remote_code=True,torch_dtype=torch.bfloat16).cuda().eval();m.requires_grad_(False)
    work=collections.Counter(); out=dict(config=cfg,rows=rs,fit=fit,parity={},results=[])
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
    def adv(e,h,b,first,times,ends,tag,pre_e=None):
        states={};scores={};cur=first;b=b.clone()
        for j in range(1,max(times)+1):
            h,b,cur=m.iterate_one_step(pre_e if pre_e is not None and j<=8 else e,h,block_idx=b,current_step=cur)
            work[tag+'_recurrent_token_layers']+=e.shape[0]*e.shape[1]*4
            if j in times:
                ll=m.predict_from_latents(h).logits[torch.arange(len(ends),device='cuda'),ends].float()
                work[tag+'_coda_token_layers']+=e.shape[0]*e.shape[1]*2
                states[j]=h.clone();scores[j]=ll
        return states,scores
    def score(log,row,g):
        target=row['gold_id'] if g==row['gold'] else row['edited_gold_id']
        other=row['edited_gold_id'] if g==row['gold'] else row['gold_id']
        p=log.softmax(-1);v=int(log.argmax());mask=log.clone();mask[target]=-torch.inf
        return {'pred_token':v,'pred_text':tok.decode([v]),'full_exact':v==target,'choice_exact':float(log[target])>float(log[other]) if target!=other else v==target,'margin':float(log[target]-mask.max()),'prob_gold':float(p[target]),'state':None}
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
                for tag,emb,start,pre in [('new_recall',f,init,None),('old_recall',e,init,None),('coordinate',f,corrected.to(init.dtype),None),('overdrive2',f,init,e+2*(f-e)),('overdrive4',f,init,e+4*(f-e)),('opposite',f,init,e-(f-e))]:
                    ss,ll=adv(emb,start,b+4*age,age,times,ends,tag,pre_e=pre)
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
