import json,ast,random,math
from pathlib import Path
import numpy as np
from transport import *
base=Path('/tmp/ac-transport-full')
panel=json.loads((base/'panel.json').read_text())['records']
sd=np.load(base/'sd_prefix.npz')
allroots=[unpack(ast.literal_eval(s)) for s in Path('/tmp/ac-transport-upstream/data/1190MS.txt').open()][:634]
parentids={r['parent'] for r in panel if r['label']=='parent'}
pool=[]
for j,p in enumerate(allroots):
    if not sd['solved_idx'][j] or j in parentids:continue
    path=list(map(int,sd['best_paths'][j][:sd['path_lengths'][j]]))
    goal,ops,peak=replay(p,path);assert trivial(goal)
    pool.append((j,p,path,ops))
out=[];same=[]
for r in panel:
    if r['label']!='parent':continue
    p=tuple(tuple(w) for w in r['root']);i=r['parent'];ops=r['primitive_witness']
    variants=[("swap",(p[1],p[0]),[(op[0],1-op[1],*op[2:]) for op in ops])]
    for j in (0,1):
        q=list(p);q[j]=inv(p[j]);variants.append((f"invert{j}",tuple(q),[("inv",j)]+ops))
        q=list(p);q[j]=rot(p[j],1);variants.append((f"rotate{j}",tuple(q),[( "conj",j,q[j][-1])]+ops))
    for label,root,w in variants:
        if root==p:
            same.append(dict(parent=i,label=label));continue
        out.append(mk_record(label,root,w,parent=i,parent_s_len=r['parent_s_len']))
for k,r in enumerate(panel):
    if r['label']!='image':continue
    j,p,path,ops=min(pool,key=lambda x:(abs(flatlen(x[1])-r['root_len']),abs(math.log1p(len(x[3]))-math.log1p(r['witness_len'])),x[0]))
    out.append(mk_record("matched_image_train",p,ops,parent=r['parent'],source=j,source_image=k,parent_s_len=len(path),native_witness=path))
print('followup new records',len(out),'unchanged',same)
Path('/tmp/ac-transport-full/followup-panel.json').write_text(json.dumps(dict(seed=20261128,records=out,unchanged=same),separators=(",",":")))
