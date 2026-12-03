"""Replay the same proposals and select the raw winner before applying the compiler."""
import itertools
import json
from pathlib import Path
import subprocess
import sys
import time

here = Path(__file__).resolve().parent
circuits = here.parent / 'consequence_circuit'
sys.path.insert(0, str(circuits))
from fresh import exact, module as m, parent
import numpy as np

confirm = json.loads((circuits/'confirm.json').read_text())
gold = np.asarray(confirm['gold'], dtype=np.uint8)
model, _ = m.base.read_checkpoint(m.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl',8)
frames = json.loads((parent/'8-summary.json').read_text())['coords'][1:]
actions = list(itertools.permutations(range(8),2))
ids = {pair:i for i,pair in enumerate(actions)}
start = time.monotonic()
child = subprocess.Popen(['/tmp/consequence-windows5','--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
assert child.stdout.readline().strip()=='READY'
startup = time.monotonic()-start
m.base.forward(model['pi'],np.zeros((32,64),'f'))
rows=[]
for k in [8,50]:
    start = time.monotonic()
    oriented = np.stack([m.orient(matrix,kind,perm) for matrix in gold for kind,perm in frames[:k]])
    seq,status,calls,_ = m.greedy(model['pi'],oriented,actions)
    assert calls == confirm['arms'][str(k)]['logical']
    raw=[]; outputs=[]
    for i,target in enumerate(confirm['gold']):
        keep=[]
        for j,(kind,perm) in enumerate(frames[:k]):
            idx=i*k+j
            if status[idx]=='solved':
                gates=[8*actions[a][0]+actions[a][1] for a in m.back(seq[idx],kind,perm,actions,ids)]
                exact(target,gates)
                keep.append((len(gates),j,gates))
        length,j,gates=min(keep)
        if k==50: assert gates == confirm['arms']['50']['sols'][i]
        child.stdin.write(' '.join(map(str,[8,41817+i*50+j,length,*gates]))+'\n')
        child.stdin.flush()
        result=json.loads(child.stdout.readline())['seq']
        exact(target,result)
        raw.append(length);outputs.append(result)
    lengths=list(map(len,outputs))
    rows.append(dict(k=k,logical=calls,raw=sum(raw)/100,compiled_after=sum(lengths)/100,
                     seconds=time.monotonic()-start,lengths=lengths))
child.stdin.close();assert child.wait()==0
all8=list(map(len,confirm['arms']['8']['sols']))
for r in rows:
    r['eight_all_wins_ties_losses']=[sum(1 for a,b in zip(all8,r['lengths']) if f(a,b)) for f in (int.__lt__,int.__eq__,int.__gt__)]
print([(r['k'],r['raw'],r['compiled_after'],r['eight_all_wins_ties_losses']) for r in rows],flush=True)
(here/'selection.json').write_text(json.dumps(dict(startup= startup, rows=rows),indent=1)+'\n')
