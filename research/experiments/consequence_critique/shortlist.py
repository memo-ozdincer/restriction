import gzip
import itertools
import json
import subprocess
import sys
import time
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'consequence_circuit'))
from fresh import exact,module as m,parent,D,matrices
import numpy as np

clock=time.perf_counter
def server(path):
    start=clock()
    p=subprocess.Popen([path,'--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    assert p.stdout.readline().strip()=='READY'
    return p,clock()-start

def compile_one(p,i,j,seq,target):
    p.stdin.write(' '.join(map(str,[8,41817+i*50+j,len(seq),*seq]))+'\n');p.stdin.flush()
    out=json.loads(p.stdout.readline())['seq']
    exact(target,out)
    return out

exclude=json.load(open(D/'confirm.json'))['gold']+json.load(gzip.open(D/'fresh.json.gz'))['gold']
gold=matrices(814902,exclude)
model,_=m.base.read_checkpoint(m.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl',8)
frames=json.load(open(parent/'8-summary.json'))['coords'][1:9]
actions=list(itertools.permutations(range(8),2))
ids={p:i for i,p in enumerate(actions)}
m.base.forward(model['pi'],np.zeros((32,64),'f'))
four,start4=server('/tmp/consequence-windows')
five,start5=server('/tmp/consequence-windows5')
start=clock()
mats=np.stack([m.orient(x,k,p) for x in gold for k,p in frames])
seq,status,calls,_=m.greedy(model['pi'],mats,actions)
targets=gold.tolist()
panels=[]
for i,board in enumerate(targets):
    drafts=[]
    for j,(kind,perm) in enumerate(frames):
        idx=i*8+j
        if status[idx]!='solved': continue
        raw=[8*actions[a][0]+actions[a][1] for a in m.back(seq[idx],kind,perm,actions,ids)]
        exact(board,raw)
        drafts.append((j,raw))
    panels.append(drafts)
generate=clock()-start
out={}
for method in ['raw_two','four_two','plus_one','all']:
    start=clock();fourcalls=fivecalls=0;results=[]
    for i,drafts in enumerate(panels):
        target=targets[i]
        ordered=sorted(drafts,key=lambda p:(len(p[1]),p[0]))
        if method=='four_two':
            compressed=[(len(compile_one(four,i,j,path,target)),j,path) for j,path in drafts]
            chosen=[(j,path) for _,j,path in sorted(compressed)[:2]];fourcalls+=len(compressed)
        elif method=='raw_two':
            chosen=ordered[:2]
        elif method=='plus_one':
            chosen=[p for p in ordered if len(p[1])<=len(ordered[0][1])+1]
        else:
            chosen=drafts
        eligible=[(len(sol),j,sol) for j,path in chosen for sol in [compile_one(five,i,j,path,target)]]
        length,j,sol=min(eligible)
        results.append(dict(selected=[j for j,_ in chosen],win=j,cost=length,path=sol))
        fivecalls+=len(chosen)
    cost=clock()-start
    out[method]=dict(mean=sum(r['cost'] for r in results)/100,rows=results,four=fourcalls,five=fivecalls,
        postprocess_seconds=cost,warm_pipeline_seconds=generate+cost,cold_pipeline_seconds=generate+cost+start5+(start4 if method=='four_two' else 0))
for p in [four,five]:
    p.stdin.close();assert p.wait()==0
for rec in out.values(): rec['matches_all']=sum(r['cost']==a['cost'] for r,a in zip(rec['rows'],out['all']['rows']))
res=dict(seed=814902,model_calls=calls,setup4=start4,setup5=start5,generation_seconds=generate,arms=out,targets=targets)
(here/'shortlist.json').write_text(json.dumps(res,separators=(',',':'))+'\n')
print({k:{kk:v for kk,v in r.items() if kk!='rows'} for k,r in out.items()})
