import argparse,collections,json,pathlib,sys,time
import torch
P=pathlib.Path(__file__).resolve();sys.path.insert(0,str(P.parents[1]/'frontier_kohli_native_stability_20261203'))
from reopen import EXPECTED,sha,model_load
def run(a):
    torch.set_num_threads(4);gen=torch.Generator(device='cpu').manual_seed(604517);st=time.monotonic();art=pathlib.Path(a.artifacts)
    assert {k:sha(art/k) for k in EXPECTED}==EXPECTED
    source=P.parents[1]/'ut_published_composition/upstream/gpt_utils_extrapolation.py';assert sha(source)=='9d5685234dcf6961030dbe9c3955f4b6d03135b8a892792ba186f66c4e655d9a';m,v=model_load(art,a.device);m.eval();m.requires_grad_(False)
    first=P.parents[1]/'frontier_kohli_native_stability_20261203/result.json';second=P.parents[1]/'frontier_kohli_common_mode_20261203/result.json'
    native1=json.loads(first.read_text())['panels']['4']['rows'];native2=json.loads(second.read_text())['families']
    work=collections.Counter();res=dict(model_hashes=EXPECTED,source_sha=sha(source),panel_hashes=[sha(first),sha(second)],panels={},device=a.device)
    def save():
        res['work']=dict(work);res['wall']=time.monotonic()-st;pathlib.Path(a.out).write_text(json.dumps(res,indent=2))
    def inp(rows):
        ids=torch.tensor([list(r)+[0]*(50-len(r)) for r in rows],device=a.device)
        return ids,(1.-(ids!=0).to(torch.float32).unsqueeze(1).unsqueeze(2))*-10000
    def step(h,mask,tag):
        for block in m.blocks:h=block(h,attention_mask=mask)[0]
        work[tag]+=h.shape[0]*h.shape[1]*len(m.blocks)
        return h
    def read(h):return m.lm_head(m.ln_f(h[:,-1]))
    def native(ids,mask):
        h=m.token_embedding(ids);history=[h.clone()];pred=[]
        for j in range(24):
            h=step(h,mask,'native');history.append(h.clone());pred.append(read(h))
        m.num_iterations=24;zz=m(ids,attention_mask=(ids!=0).long()).logits[:,-1]
        work['parity']+=ids.numel()*24*4;assert torch.allclose(zz,pred[-1],atol=1e-3,rtol=1e-4)
        return history,torch.stack(pred,1)
    def compact(p,g,c):
        ps=p.softmax(-1);g=torch.tensor(g,device=a.device);c=torch.tensor(c,device=a.device)
        return {'pred':p.argmax(-1).cpu().tolist(),'p_factual':ps.gather(-1,g[:,None,None].expand(-1,p.shape[1],1)).squeeze(-1).cpu().tolist(),'p_donor':ps.gather(-1,c[:,None,None].expand(-1,p.shape[1],1)).squeeze(-1).cpu().tolist()}
    with torch.inference_mode():
        for name,bank in [('original',native1),('fresh_prior',native2)]:
            rr=[];res['panels'][name]=rr
            for off in range(0,len(bank),4):
                cur=bank[off:off+4];rows=[r for f in cur for r in f['rows']];g=[v for r in cur for v in r['target']]
                idx=lambda js:[6*i+j for i in range(len(cur)) for j in js];di=idx([4,5,4,5,0,1]);si=idx([2,3,0,1,4,5]);identity=list(range(len(rows)));c=[g[k] for k in di]
                ids,mask=inp(rows);history,z=native(ids,mask)
                records=[dict(index=off+i,target=g[i*6:i*6+6],donor=c[i*6:i*6+6],native=z[i*6:i*6+6].argmax(-1).cpu().tolist(),arms={}) for i in range(len(cur))]
                for tag,index,l in [('lambda1',di,1.),('lambda2',di,2.),('lambda4',di,4.),('opposite',di,-1.),('random_lambda2',di,2.),('random_lambda4',di,4.),('same_meaning',si,2.),('noop',identity,2.)]:
                    hpad=history[8][:,-1].clone();log=[read(history[8])];deltas=[]
                    for t in range(8,24):
                        ho=history[t].clone();ho[:,-1]=hpad;hn=history[t][index].clone();hn[:,-1]=hpad
                        uo=step(ho,mask,tag)[:,-1];un=step(hn,mask,tag)[:,-1];delta=un-uo;scale=l if t<16 else 1.
                        if tag.startswith('random'):
                            rand=torch.randn(delta.shape,generator=gen).to(a.device);rand=rand/(rand.norm(dim=-1,keepdim=True)+1e-12)*delta.norm(dim=-1,keepdim=True)
                            hpad=un+(scale-1.)*rand
                        else:hpad=uo+scale*delta
                        log.append(m.lm_head(m.ln_f(hpad)))
                        deltas.append(delta.norm(dim=-1).cpu().tolist())
                    zz=torch.stack(log,1)
                    if tag=='noop':assert torch.allclose(zz,z[:,7:24],atol=1e-3,rtol=1e-4)
                    for j,r in enumerate(records):
                        sl=slice(j*6,j*6+6);r['arms'][tag]=compact(zz[sl],g[sl],c[sl]);r['arms'][tag]['transition_delta_norm']=[d[sl] for d in deltas]
                rr.extend(records);save();print(name,len(rr),'/',len(bank),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--artifacts',required=True);p.add_argument('--out',required=True);p.add_argument('--device',default='mps');run(p.parse_args())
