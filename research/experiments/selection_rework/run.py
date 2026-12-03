"""Spend a bounded number of exact local compiler passes on frozen neural drafts."""
import argparse
import gzip
import hashlib
import itertools
import json
import random
import subprocess
import sys
import time
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / 'consequence_circuit'))
from fresh import matrices, exact, module as model, parent, D
import numpy as np


def shuffle(path, seed):
    rng = random.Random(seed)
    ready_order = []
    remaining = list(path)
    while remaining:
        controls = targets = 0
        options = []
        for i, gate in enumerate(remaining):
            c, t = divmod(gate, 8)
            if not (controls >> t & 1 or targets >> c & 1):
                options.append(i)
            controls |= 1 << c
            targets |= 1 << t
        ready_order.append(remaining.pop(rng.choice(options)))
    return ready_order


def transform(seq, mode):
    if mode & 1:
        seq = seq[::-1]
    if mode & 2:
        seq = [(g % 8) * 8 + g // 8 for g in seq]
    return seq


def draft_panel(seed):
    exclusions = []
    for file,key in [(D/'fresh.json.gz','gold'),(D/'confirm.json','gold'),
                     (here.parent/'consequence_critique/shortlist.json','targets')]:
        with (gzip.open(file,'rt') if file.suffix=='.gz' else file.open()) as src:
            exclusions.extend(json.load(src)[key])
    for p in here.glob('panel-*.json.gz'):
        with gzip.open(p,'rt') as src:
            panel=json.load(src)
        if panel['seed']!=seed:
            exclusions.extend(panel['targets'])
    gold = matrices(seed,exclusions)
    checkpoint = model.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl'
    network,_=model.base.read_checkpoint(checkpoint,8)
    frames=json.loads((parent/'8-summary.json').read_text())['coords'][1:9]
    actions=list(itertools.permutations(range(8),2))
    indices={pair:i for i,pair in enumerate(actions)}
    mats=np.stack([model.orient(x,k,p) for x in gold for k,p in frames])
    start=time.perf_counter()
    seq,status,calls,_=model.greedy(network['pi'],mats,actions)
    elapsed=time.perf_counter()-start
    banks=[]
    for i,board in enumerate(gold.tolist()):
        drafts=[]
        for j,(kind,perm) in enumerate(frames):
            index=8*i+j
            path=[8*actions[a][0]+actions[a][1] for a in model.back(seq[index],kind,perm,actions,indices)]
            if status[index]=='solved':
                exact(board,path)
            drafts.append(dict(path=path,status=status[index]))
        banks.append(drafts)
    assert calls==sum(len(d['path']) for row in banks for d in row)
    return dict(seed=seed,targets=gold.tolist(),drafts=banks,seconds=elapsed,calls=calls,
                checkpoint=hashlib.sha256(checkpoint.read_bytes()).hexdigest())


def main(seed,exe):
    panel=draft_panel(seed)
    proc=subprocess.Popen([exe,'--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    assert proc.stdout.readline().strip()=='READY'
    def optimize(path):
        proc.stdin.write(' '.join(map(str,[8,0,len(path),*path]))+'\n')
        proc.stdin.flush()
        return json.loads(proc.stdout.readline())
    trials=[]
    for i,(board,drafts) in enumerate(zip(panel['targets'],panel['drafts'])):
        row=[]
        for j,draft in enumerate(drafts):
            if draft['status']!='solved':
                row.append({})
                continue
            raw=draft['path']
            histories={}
            for name in ['chain','restart','random','repeat']:
                best=raw
                steps=[]
                for t in range(8):
                    mode=t%4 if name in ('chain','restart') else 0
                    proposal=raw if name=='restart' else best
                    if (t>=4 and name in ('chain','restart')) or (name=='random' and t>0):
                        proposal=shuffle(proposal, seed+1000*i+10*j+t)
                    result=optimize(transform(proposal,mode))
                    out=transform(result['seq'],mode)
                    exact(board,out)
                    if len(out)<len(best):
                        best=out
                    steps.append(dict(path=out,probes=result['probes'],us=result['us']))
                histories[name]=steps
            row.append(histories)
        trials.append(row)
    proc.stdin.close()
    assert proc.wait()==0
    panel['passes']=trials
    with gzip.open(here/f'panel-{seed}.json.gz','wt') as dst:
        json.dump(panel,dst,separators=(',',':'))
    results={}
    for k,t in [(1,8),(2,4),(4,2),(8,1),(8,2),(8,4),(8,8)]:
        for name in ['chain','restart','random','repeat']:
            costs=[]; probes=uses=calls=0
            for drafts,row in zip(panel['drafts'],trials):
                options=[]
                for d,record in zip(drafts[:k],row[:k]):
                    calls+=len(d['path'])
                    if record:
                        for step in record[name][:t]:
                            options.append(len(step['path']))
                            probes+=step['probes'];uses+=1
                costs.append(min(options,default=101))
            results[f'{name}-{k}x{t}']=dict(costs=costs,total=sum(costs),misses=costs.count(101),
                                             probes=probes,compilations=uses,calls=calls)
    (here/f'summary-{seed}.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
    print([(k,v['total'],v['misses']) for k,v in results.items() if k.startswith('chain-')])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('seed',type=int)
    p.add_argument('executable')
    args=p.parse_args()
    main(args.seed,args.executable)
