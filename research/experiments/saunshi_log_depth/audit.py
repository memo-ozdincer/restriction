"""Audit exact labels, same-multiset counterfactuals, paired streams and frozen predictions."""
import json,hashlib,os
from pathlib import Path
import numpy as np
import torch
from run import Model, literal, exact, sha, dataset, BATCH,NATIVE,predict,stats,TRAIN_LOOPS

def audit():
    torch.set_num_threads(1);torch.set_num_interop_threads(1);rs={}
    for f in sorted(Path('results').glob('*.json')):
        r=json.loads(f.read_text());a=r['args'];m=Model();m.load_state_dict(torch.load(f.with_suffix('.pt'),map_location='cpu',weights_only=True));assert sha(*[v.detach().numpy() for v in m.state_dict().values()])==r['train']['final']
        # Independently reconstruct matching native task stream and budget.
        rng=np.random.default_rng(a['seed']);h=hashlib.sha256()
        for step in range(a['steps']):
            mx=1 if step<a['steps']//5 else 2 if step<2*a['steps']//5 else 4
            p=rng.integers(1,mx+1,size=BATCH);x,y=dataset(rng,NATIVE,p);h.update(x.tobytes()+p.tobytes()+y.tobytes())
        assert h.hexdigest()==r['train']['train_hash'];assert r['train']['node_ticks']==a['steps']*BATCH*NATIVE*TRAIN_LOOPS
        assert r['train']['pair_ticks']==a['steps']*BATCH*NATIVE*NATIVE*TRAIN_LOOPS
        panels=0;cases=0
        for k,v in r['eval'].items():
            n,p=map(int,k.split('-'));d={j:np.asarray(w,dtype=np.int64) for j,w in v['raw'].items()};x=d['x'];y=d['y'];aa=d['counter_a'];bb=d['counter_b'];ya=d['counter_ya'];yb=d['counter_yb'];T=len(v['planted']['correct'])
            assert sha(x,y,aa,bb,ya,yb)==v['bank_sha256'];assert np.array_equal(np.sort(aa,axis=1),np.sort(bb,axis=1));assert np.array_equal(aa[:,-1],bb[:,-1]);assert np.all(ya!=yb)
            for xx,yy,pp,key in ((x,y,d['pred'],'planted'),(aa,ya,d['pred_a'],'counterfactual_a'),(bb,yb,d['pred_b'],'counterfactual_b')):
                assert all(int(z)==exact(t,p)==literal(t,p)[0] for t,z in zip(xx,yy));assert np.array_equal(predict(m,xx,p,T),pp);assert stats(pp,yy)==v[key];panels+=1;cases+=len(yy)
            assert ((d['pred_a']==ya[:,None])&(d['pred_b']==yb[:,None])).sum(0).tolist()==v['counterfactual_both']
        rs[f.stem]=dict(panels=panels,case_labels=cases,train_hash=r['train']['train_hash'],initial=r['train']['initial'],node_ticks=r['train']['node_ticks'],pair_ticks=r['train']['pair_ticks'],banks={k:v['bank_sha256'] for k,v in r['eval'].items()})
    q=list(rs.values());assert all(v==q[0] for v in q);print(json.dumps(rs,indent=2))
if __name__=='__main__':audit()
