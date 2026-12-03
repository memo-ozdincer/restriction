import gzip
import json
from collections import Counter
from pathlib import Path
import numpy as np

root=Path(__file__).parent
data=json.load(gzip.open(root/'native.json.gz'))
records=data['records']
pairs=[]
root_results=[]
def cost(r):
    return len(r['assembly'])
for i,picks in enumerate(data['picks']):
    pool=[r for r in records if r['root']==i]
    drafts={r['index']:r for r in pool if r['method']=='raw'}
    finished=[r for r in pool if r['method']=='optimized']
    for done in finished:
        original=drafts[done['index']]
        pairs.append(dict(root=i,index=done['index'],gates_saved=len(original['path'])-len(done['path']),
                          native_saved=cost(original)-cost(done),raw=original['name'],done=done['name']))
    best=min(map(cost,finished))
    tied=min(cost(r) for r in finished if len(r['path'])==min(len(q['path']) for q in finished))
    cheap=min(cost(r) for r in pool if r['method'] in ('direct','cse'))
    root_results.append(dict(root=i,strict_wrong_order=tied>best,
                           raw_preservation=min(best,cheap)-min(map(cost,pool))))
shortened=[p for p in pairs if p['gates_saved']>0]
summary=dict(proposals=len(pairs),strict_cnot_saving=len(shortened),
    same_proposal_native=Counter('shorter' if p['native_saved']>0 else 'longer' if p['native_saved']<0 else 'tie' for p in shortened),
    strict_rank_inversions=sum(r['strict_wrong_order'] for r in root_results),
    raw_matters=sum(r['raw_preservation']>0 for r in root_results),
    raw_gate_units_saved=sum(r['raw_preservation'] for r in root_results),
    inversion_witness=min(shortened,key=lambda p:(p['native_saved'],-p['gates_saved'])))
(root/'audit.json').write_text(json.dumps(dict(summary=summary,pairs=pairs,roots=root_results),separators=(',',':'))+'\n')
print(summary)
w=summary['inversion_witness']
for k in ('raw','done'):
    rec=next(r for r in records if r['name']==w[k])
    print(k,len(rec['path']),Counter(s.split()[0] for s in rec['assembly']))
