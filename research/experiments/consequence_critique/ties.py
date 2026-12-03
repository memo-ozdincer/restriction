import itertools
import json
import subprocess
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'consequence_circuit'))
from fresh import exact,module as m,parent,D
import numpy as np

r=json.load(open(D/'confirm.json'))
gold=np.asarray(r['gold'],np.uint8)
model,_=m.base.read_checkpoint(m.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl',8)
frames=json.load(open(parent/'8-summary.json'))['coords'][1:9]
actions=list(itertools.permutations(range(8),2))
ids={p:i for i,p in enumerate(actions)}
mats=np.stack([m.orient(x,k,p) for x in gold for k,p in frames])
seq,status,calls,_=m.greedy(model['pi'],mats,actions)
assert calls==r['arms']['8']['logical']
proc=subprocess.Popen(['/tmp/consequence-windows5','--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
assert proc.stdout.readline().strip()=='READY'
rows=[]
for i,board in enumerate(r['gold']):
    proposals=[]
    for j,(kind,perm) in enumerate(frames):
        idx=i*8+j
        if status[idx]!='solved':
            continue
        raw=[8*actions[a][0]+actions[a][1] for a in m.back(seq[idx],kind,perm,actions,ids)]
        exact(board,raw)
        proc.stdin.write(' '.join(map(str,[8,41817+i*50+j,len(raw),*raw]))+'\n')
        proc.stdin.flush()
        comp=json.loads(proc.stdout.readline())['seq'];exact(board,comp)
        proposals.append(dict(j=j,raw=len(raw),compiled=len(comp)))
    small=min(p['raw'] for p in proposals)
    best=min(p['compiled'] for p in proposals)
    assert best==len(r['arms']['8']['sols'][i])
    rows.append(dict(root=i,proposals=proposals,raw_min=small,best=best,
                     necessary_excess=min(p['raw'] for p in proposals if p['compiled']==best)-small))
proc.stdin.close();assert proc.wait()==0
summary={}
for delta in (0,1,2,3,100):
    opts=[[p for p in row['proposals'] if p['raw']<=row['raw_min']+delta] for row in rows]
    costs=[min(p['compiled'] for p in x) for x in opts]
    summary[str(delta)]=dict(gates=sum(costs),calls=sum(map(len,opts)),worse=sum(c>row['best'] for c,row in zip(costs,rows)))
print(summary)
(here/'ties.json').write_text(json.dumps(dict(summary=summary,rows=rows),separators=(',',':'))+'\n')
