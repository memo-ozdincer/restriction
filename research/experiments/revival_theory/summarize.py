import argparse,json,hashlib,gzip
from pathlib import Path
import numpy as np
import run as r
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
        rows.append(dict(seed=x['seed'],arm=x['arm'],common=mean('common_values',ids),switch=mean('switch',ids),final=mean('final',ids),hard=mean('final',hard),deep=mean('final',deep),train=mean('final',r.TRAIN),common_train=mean('common_values',r.TRAIN),active=e['active'],padded=e['padded'],mixed=e['mixed'],branch_mixed=e.get('branch_mixed',0),branch_groups=e.get('branch_groups',0),branch_hits=e.get('branch_hits',0),unique_revived=e.get('unique_revived',0),unique_repaired=e.get('unique_repaired',0),prefix_grad=e.get('prefix_gradient_tokens',0),root_hits=e['root_hits'],replay_error=float(err)))
for x in rows:print(x)
for arm in arms:
    rr=[x for x in rows if x['arm']==arm]
    print(arm,{k:round(float(np.mean([x[k] for x in rr])),5) for k in ['common','common_train','switch','final','hard','deep','train','mixed','branch_mixed','branch_groups','branch_hits','unique_revived','unique_repaired','prefix_grad','root_hits']})
(a.directory/'summary.json').write_text(json.dumps(rows,indent=2))
