"""Independent exact label/count verification of frozen canonical output arrays."""
import json,numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent
z=np.load(HERE/'canonical_raw.npz');j=json.loads((HERE/'canonical.json').read_text());total=0
def power(f,p):
 y=np.tile(np.arange(f.shape[1]),(len(f),1))
 for _ in range(p):y=np.take_along_axis(f,y,axis=1)
 return y
for name,modes in j.items():
 base=np.load(HERE/name/'ood.npz')
 for mode,r in modes.items():
  for key,val in r['banks'].items():
   n,p=map(int,key.split('-')[:2]);kind=key.split('-')[2];pre=f'{name}-{mode}-{key}'
   if kind=='cf':
    f,g,y,yy=[base[key+'_'+k] for k in ('f','g','y','yy')]
    assert np.array_equal(y,power(f,p)) and np.array_equal(yy,power(g,p))
    a,b=z[pre+'_a'],z[pre+'_b'];aa=(a==y).all(1);bb=(b==yy).all(1)
    assert (aa&bb).sum()==val['both'] and aa.sum()==val['first'] and bb.sum()==val['second'];total+=y.size+yy.size
   else:
    f,y=[base[key+'_'+k] for k in ('f','y')];trace=z[pre+'_trace'];assert np.array_equal(y,power(f,p))
    for t,ss in enumerate(val['stages']):
     truth=power(f,2**t);ok=trace[:,t]==truth;assert ok.sum()==ss['nodes'] and ok.all(1).sum()==ss['whole'];total+=truth.size
    assert (trace[:,-1]==y).sum()==val['nodes'] and (trace[:,-1]==y).all(1).sum()==val['whole']
(HERE/'verify_canonical.json').write_text(json.dumps(dict(all_labels_and_scores_verified=total,models=list(j)),indent=2)+'\n')
print(total,'labels/scores verified')
