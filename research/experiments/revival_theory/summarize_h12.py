import argparse,json,hashlib,gzip
from pathlib import Path
import numpy as np
import run_h12 as r
ap=argparse.ArgumentParser();ap.add_argument('directory',type=Path);a=ap.parse_args()
m=json.loads((a.directory/'metadata.json').read_text());sha=r.setup();assert sha==m['sha256'];assert m['train']==r.TRAIN.tolist()
def loadseed(s):
    path=a.directory/f'seed{s}.json'
    return json.loads(path.read_text() if path.exists() else gzip.decompress(Path(str(path)+'.gz').read_bytes()))
data=[loadseed(s) for s in range(42,46)]
arms=r.ARMS;rows=[]
for s in data:
    assert len({x['common_hash'] for x in s['results']})==1
    for x in s['results']:
        e=x['exposure'];q=x['specialization'];assert e['padded']==600*r.H*r.G*r.B and q['padded']==300*r.H*r.G*r.B
        assert e['active']<=e['padded'] and q['active']<=q['padded']
        assert 0<=e.get('unique_repaired',0)<=e.get('unique_revived',0)
        p=r.Policy(x['seed']);p.w=[np.asarray(w,np.float32) for w in x['weights']]
        err=np.max(np.abs(np.asarray(x['final'])-np.asarray(r.eval_policy(p))))
        assert err<1e-5,err
        ids=r.TEST;hard=ids[r.D[ids]>=7];deep=ids[r.D[ids]>=8]
        mean=lambda k,z:float(np.mean(np.asarray(x[k])[z]))
        events=x['events'];assert len(events)==e.get('branch_groups',0)
        counts={};zero=set();later=set();winners=[];ages=[];score=[];js=[];obs=[];impossible=0;repaired_prior=[]
        for u,root,d,state,k,age,sc,dr,prior,pre,suf in events:
            assert root in r.TRAIN and d==len(pre) and age>=1 and 0<=k<=r.B
            truth=r.TRUTH[root]
            for ac in pre:
                i,j=r.ACT[ac];truth=tuple(v^(((v>>j)&1)<<i) for v in truth)
            assert truth==r.TRUTH[state]
            key=(root,d,state);counts[key]=counts.get(key,0)+1
            if not k:zero.add(key)
            elif key in zero:later.add(key)
            if suf is not None:
                assert k>0 and len(pre)+len(suf)<=r.H and r.replay(root,pre+suf)
                winners.append(key);repaired_prior.append(prior)
            else:assert k==0
            if r.D[state]>r.H-d:assert k==0;impossible+=1
            ages.append(age);score.append(sc);js.append(dr);obs.append(k/r.B)
        assert len(counts)==e.get('unique_revived',0)
        assert len(set(winners))==e.get('unique_repaired',0)
        assert len(later)==e.get('zero_then_repaired',0)
        diagnostics=dict(group_examples=len(winners),zero_then_repaired=len(later),groups_with_zero=len(zero),mean_source_age=float(np.mean(ages)) if ages else 0.,mean_score=float(np.mean(score)) if score else 0.,mean_drift=float(np.mean(js)) if js else 0.,avg_realized_mixed=float(np.mean([p*(1-p) for p in obs])) if obs else 0.,impossible_groups=impossible,max_state_reuses=max(counts.values(),default=0),prior_mean_on_repaired=float(np.mean(repaired_prior)) if repaired_prior else 0.)
        rows.append(dict(**diagnostics,seed=x['seed'],arm=x['arm'],common=mean('common_values',ids),switch=mean('switch',ids),final=mean('final',ids),hard=mean('final',hard),deep=mean('final',deep),train=mean('final',r.TRAIN),common_train=mean('common_values',r.TRAIN),active=e['active'],padded=e['padded'],mixed=e['mixed'],branch_mixed=e.get('branch_mixed',0),branch_groups=e.get('branch_groups',0),branch_hits=e.get('branch_hits',0),unique_revived=e.get('unique_revived',0),unique_repaired=e.get('unique_repaired',0),prefix_grad=e.get('prefix_gradient_tokens',0),root_hits=e['root_hits'],replay_error=float(err)))
for x in rows:print(x)
for arm in arms:
    rr=[x for x in rows if x['arm']==arm]
    print(arm,{k:round(float(np.mean([x[k] for x in rr])),5) for k in ['common','common_train','switch','final','hard','deep','train','mixed','branch_mixed','branch_groups','branch_hits','unique_revived','unique_repaired','prefix_grad','root_hits','zero_then_repaired','groups_with_zero','mean_source_age','mean_score','mean_drift','avg_realized_mixed','impossible_groups','max_state_reuses','prior_mean_on_repaired']})
(a.directory/'summary.json').write_text(json.dumps(rows,indent=2))
