import json,collections,hashlib
from pathlib import Path
import numpy as np
import run as r
root=Path(__file__).resolve().parent
out={}
for domain in ['sliding','hanoi','sokoban']:
    d=json.loads((root/'results'/f'{domain}.json').read_text());r.setup(domain)
    assert [list(s) for s in r.ST]==d['states']
    assert r.D.tolist()==d['dist']
    check=0
    for seed,rows,active,succ in d['source']:
        for rid,depth,state,prefix,suffix in rows:
            assert rid in d['train'] and depth==len(prefix)>0 and len(prefix)+len(suffix)<=r.H
            assert r.check(rid,prefix)==r.ST[state]
            assert r.GOAL[r.ST.index(r.check(rid,prefix+suffix))]
            check+=1
    res={};train=np.array(d['train']);test=np.array(d['test']);hard=test[r.D[test]>r.D[train].max()]
    near=test[r.D[test]<=r.D[train].max()]
    def means(v):
        v=np.asarray(v);return [float(v[train].mean()),float(v[near].mean()),float(v[hard].mean()),float(v[test].mean())]
    for q in d['pre']:res[f"common-{q['seed']}"]={'scores':means(q['values'])}
    for q in d['results']:
        pol=r.Pol(q['seed']);pol.w=[np.array(v,'f') for v in q['weights']]
        v=r.exact(pol);assert np.max(np.abs(v-q['values']))<1e-5
        own=[a for a in d['results'] if a['seed']==q['seed'] and a['mode']=='own-matched'][0]
        if q['mode']=='peer-matched':assert q['restore']==own['restore']
        assert q['digest']==next(a['digest'] for a in d['pre'] if a['seed']==q['seed'])
        budget=q['tot']['padded']+(0 if q['mode']=='ordinary-extra' else len(train)*r.SOURCE*r.H)
        assert budget==(r.POST*r.G*r.B+len(train)*r.SOURCE)*r.H
        res[f"{q['mode']}-{q['seed']}"]={'scores':means(v),'switch':means(q['switch']),'active':q['tot']['active'],'padded_total':budget,'restores':sum(x[2] for x in q['restore'])}
    agg={}
    for mode in ['common',*r.MODES]:
        arr=np.array([res[f'{mode}-{s}']['scores'] for s in r.SEEDS])
        agg[mode]={'means':arr.mean(0).tolist(),'seeds':arr.tolist()}
    out[domain]=dict(train=len(train),near=len(near),hard=len(hard),source_certificates=check,summary=agg,rows=res)
(root/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
for domain,d in out.items():
 print(domain,'source certs',d['source_certificates'])
 for k,v in d['summary'].items(): print(k,[round(x*100,2) for x in v['means']])
