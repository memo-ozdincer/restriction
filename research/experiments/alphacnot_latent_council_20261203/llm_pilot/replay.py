import json, argparse, copy, time, os
from pathlib import Path
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from run import install, restore, snap, flat, make_inputs, forward, policy, sample_logp, serialize_logits

def main():
    p=argparse.ArgumentParser();p.add_argument('--previous',required=True);p.add_argument('--out',required=True);args=p.parse_args()
    st=time.monotonic();old=Path(args.previous);out=Path(args.out);j=json.loads((old/'output.json').read_text());a=j['arms']['joint'];rows=j['data']['train']
    model=AutoModelForCausalLM.from_pretrained(old/'ouro',local_files_only=True,trust_remote_code=True,torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    tok=AutoTokenizer.from_pretrained(old/'ouro',local_files_only=True);digitids=j['metadata']['digits']
    mods=install(model);params=[x for m in mods for x in (m.A,m.B)]
    tape=torch.load(old/'joint_adapters.pt',map_location='cpu',weights_only=True)
    result=dict(job=os.environ.get('SLURM_JOB_ID'),source_job=j['metadata']['slurm'],events=[],replay=[])
    for record in a['updates']:
        t=record['t'];events=[]
        for i in range(8):
            if record['after']['Q'][i] >= record['before']['Q'][i]-1e-8:continue
            ds=sorted({d for d,r,adv in zip(record['depth'][i],record['rewards'][i],record['adv'][i]) if r>0 and adv>0})
            for d in ds:
                k=next(k for k,(dd,r,adv) in enumerate(zip(record['depth'][i],record['rewards'][i],record['adv'][i])) if dd==d and r>0 and adv>0)
                e=max([e for e in range(4) if e!=d],key=lambda e:record['before']['q'][i][e]);events.append((i,d,k,e))
        if not events:continue
        state=tape['preupdates'][t];poststate=tape['preupdates'][t+1] if t<3 else tape['final'];restore(mods,state)
        prevec=flat(params,params);postvec=torch.cat([poststate[f'{i}.{k}'].cuda().flatten() for i in range(len(mods)) for k in ('A','B')]);delta=postvec-prevec
        for m in mods:m.capture=True;m.calls=[]
        inp=make_inputs(tok,rows[t*8:(t+1)*8],digitids)
        logits,lp,_=forward(model,inp,digitids,True);labels=inp[-1];al=logits.log_softmax(-1)
        ds=np.array(record['depth']);an=np.array(record['answers']);adv=torch.tensor(record['adv'],device='cuda')
        selected=sample_logp(logits,lp,ds,an,'joint');obj=(selected*adv).mean()
        q=al.exp().gather(2,labels[:,None,None].expand(-1,4,1)).squeeze(2);Q=(q*lp.exp()).sum(1)
        pre=serialize_logits(logits,lp,labels,digitids,None)
        def grad(z,which=params):return torch.autograd.grad(z,which,retain_graph=True,allow_unused=True)
        rawg=grad(obj);fullg=flat(rawg,params);expectedg=flat(grad(Q.mean()),params)
        copies=[v for m in mods for call in m.calls for v in call]
        assert all(len(m.calls)==4 for m in mods)
        def occurrences(z):
            vals=grad(z,copies);arr=[]
            for tick in range(4):
                v=[];c=[]
                for idx in range(len(mods)):
                    off=idx*8+tick*2;v.extend(vals[off:off+2]);c.extend(copies[off:off+2])
                arr.append(flat(v,c))
            return torch.stack(arr)
        for i,d,k,e in events:
            y=int(labels[i]);source=selected[i,k];target=al[i,e,y]
            v=flat(grad(source),params);w=flat(grad(target),params);z=flat(grad(Q[i]),params)
            rootg=flat(grad((selected[i]*adv[i]).sum()/selected.numel()),params)
            vv=occurrences(source);ww=occurrences(target);mat=vv@ww.T
            dot=lambda g:[float(torch.dot(g,x)) for x in (v,w,z)]
            result['events'].append(dict(t=t,row=i,source=d+1,target=e+1,adv=float(adv[i,k]),Q0=record['before']['Q'][i],Q1=record['after']['Q'][i],
                altq0=record['before']['q'][i][e],altq1=record['after']['q'][i][e],source_mass0=record['before']['mass'][i][d],source_mass1=record['after']['mass'][i][d],
                matrix=mat.cpu().tolist(),diagonal=float(mat.diag().sum()),tied=float(mat.sum()),cross=float(mat.sum()-mat.diag().sum()),
                actual_tied=float(torch.dot(v,w)),v_res=float((vv.sum(0)-v).norm()/(v.norm()+1e-12)),w_res=float((ww.sum(0)-w).norm()/(w.norm()+1e-12)),
                # columns: source logscore, alternate log q, total Q
                full_gradient=dot(fullg),same_root_gradient=dot(rootg),exact_batch_reward_gradient=dot(expectedg),actual_Adam_displacement=dot(delta)))
        for m in mods:m.capture=False;m.calls=[]
        optimizer=torch.optim.AdamW(params,lr=.0001,weight_decay=0);optimizer.load_state_dict(copy.deepcopy(tape['optimizer_preupdates'][t]));optimizer.zero_grad(set_to_none=True)
        for pp,g in zip(params,rawg):pp.grad=None if g is None else -g.detach().clone()
        optimizer.step()
        actual_after=flat(params,params)
        with torch.no_grad():
            l,p,_=forward(model,inp,digitids,True);adam=serialize_logits(l,p,labels,digitids,None)
            targetvec=prevec+fullg*(delta.norm()/fullg.norm().clamp_min(1e-12))
            pos=0
            for pp in params:
                pp.copy_(targetvec[pos:pos+pp.numel()].reshape_as(pp));pos+=pp.numel()
            l,p,_=forward(model,inp,digitids,True);sgd=serialize_logits(l,p,labels,digitids,None)
        result['replay'].append(dict(t=t,pre_logit_error=float(np.max(np.abs(np.array(pre['logits'])-np.array(record['before']['logits'])))),
            loss_error=float(-obj.detach())-record['loss'],post_param_error=float((actual_after-postvec).abs().max()),
            post_logit_error=float(np.max(np.abs(np.array(adam['logits'])-np.array(record['after']['logits'])))),step_norm=float(delta.norm()),
            pre=pre,adam=adam,matched_norm_sgd=sgd))
        print('replayed',t,len(events),result['replay'][-1]['post_logit_error'],flush=True)
        out.write_text(json.dumps(result,allow_nan=False)+'\n')
        del logits,lp,al,selected,obj,q,Q,copies,rawg
    assert len(result['events'])==12
    result['seconds']=time.monotonic()-st;result['peak_cuda_bytes']=torch.cuda.max_memory_allocated();out.write_text(json.dumps(result,allow_nan=False)+'\n')
if __name__=='__main__':main()
