import argparse,collections,json,pathlib,sys,time
import torch
P=pathlib.Path(__file__).resolve();sys.path.insert(0,str(P.parents[1]/'frontier_kohli_native_stability_20261203'))
from reopen import EXPECTED,sha,model_load
def run(a):
    torch.set_num_threads(4);torch.manual_seed(604516);st=time.monotonic();art=pathlib.Path(a.artifacts)
    assert {k:sha(art/k) for k in EXPECTED}==EXPECTED
    source=P.parents[1]/'ut_published_composition/upstream/gpt_utils_extrapolation.py';assert sha(source)=='9d5685234dcf6961030dbe9c3955f4b6d03135b8a892792ba186f66c4e655d9a'
    nativepath=P.parents[1]/'frontier_kohli_native_stability_20261203/result.json';prior=json.loads(nativepath.read_text())['panels']['4']['rows']
    m,v=model_load(art,a.device);m.eval();m.requires_grad_(False)
    work=collections.Counter();res=dict(model_hashes=EXPECTED,source_sha=sha(source),prior_sha=sha(nativepath),rows=[],device=a.device)
    def save():
        res['work']=dict(work);res['wall']=time.monotonic()-st;pathlib.Path(a.out).write_text(json.dumps(res,indent=2))
    def fwd(rows,mode='native',donor=None,age=None,di=None):
        ids=torch.tensor([r+[0]*(50-len(r)) for r in rows],device=a.device);mask=(ids!=0).long()
        reads=[];snaps={};ct=0;stats=[]
        emb=m.token_embedding(ids);delta=emb[di]-emb if di is not None else None
        def hook(mod,inp,o):
            nonlocal ct
            ct+=1;h=o[0]
            if donor is not None and ct>=age:
                h=h.clone()
                if mode in ('prefix_once','prefix_persistent','prefix_same','all_nonpad'):
                    if mode!='prefix_once' or ct==age:
                        n=49 if mode=='all_nonpad' else 5
                        h[:,:n]=donor[ct][di,:n]
                elif mode=='embed_delta':
                    h[:,:5]+=delta[:,:5]
                elif mode=='noop':h[:,:5]=donor[ct][:,:5]
                else:raise ValueError(mode)
            snaps[ct]=h.clone()
            reads.append(m.lm_head(m.ln_f(h))[:,-1,:])
            if donor is not None:
                r=h[:,-1].float();d=donor[ct][di,-1].float()
                stats.append({'pad_norm':r.norm(dim=-1).cpu().tolist(),'pad_donor_dist':(r-d).norm(dim=-1).cpu().tolist()})
            return(h,*o[1:])
        m.num_iterations=16;h=m.blocks[-1].register_forward_hook(hook)
        try:z=m(input_ids=ids,attention_mask=mask).logits[:,-1,:]
        finally:h.remove()
        assert ct==16 and torch.equal(z,reads[-1]);work[mode]+=len(rows)*50*16*4
        return torch.stack(reads,1),snaps,stats
    with torch.inference_mode():
        for off in range(0,len(prior),4):
            cur=prior[off:off+4];rows=[list(x) for r in cur for x in r['rows']]
            idx=lambda js:[6*i+j for i in range(len(cur)) for j in js]
            di=idx([4,5,4,5,0,1]);si=idx([2,3,0,1,4,5]);gold=[x for r in cur for x in r['target']];cf=[gold[i] for i in di]
            z,states,_=fwd(rows);assert z.argmax(-1).tolist()==[v for r in cur for v in r['native']['pred']]
            records=[dict(index=off+i,target=gold[i*6:i*6+6],donor=cf[i*6:i*6+6],native=z[i*6:i*6+6].argmax(-1).cpu().tolist(),arms={}) for i in range(len(cur))]
            for age,mode in [(2,'prefix_once'),(8,'prefix_once'),(8,'prefix_persistent'),(8,'prefix_same'),(8,'all_nonpad'),(8,'embed_delta'),(8,'noop')]:
                ids=si if mode=='prefix_same' else di
                zz,_,ss=fwd(rows,mode=mode,donor=states,age=age,di=ids)
                if mode=='noop':assert torch.equal(zz,z)
                for i,r in enumerate(records):
                    sl=slice(i*6,i*6+6); x=zz[sl];p=x.softmax(-1);g=torch.tensor(gold[sl],device=a.device);c=torch.tensor(cf[sl],device=a.device)
                    r['arms'][f'a{age}_{mode}']={'pred':x.argmax(-1).cpu().tolist(),'p_factual':p.gather(-1,g[:,None,None].expand(-1,16,1)).squeeze(-1).cpu().tolist(),'p_donor':p.gather(-1,c[:,None,None].expand(-1,16,1)).squeeze(-1).cpu().tolist(),'state':[{k:v[sl] for k,v in s.items()} for s in ss]}
            res['rows'].extend(records);save();print(off+len(cur),'/',len(prior),flush=True)
    save()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--artifacts',required=True);p.add_argument('--out',required=True);p.add_argument('--device',default='mps');run(p.parse_args())
