import json,gzip,itertools,hashlib
from pathlib import Path
from multiprocessing import get_context
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from augment import job,setup,here,counterexample

def frame(core,a,b):
    labels=list(range(27));labels[a],labels[b]=labels[b],labels[a]
    layers=[]
    for l in core:
        out=[]
        for i,j in l:
            edge=sorted((labels[i],labels[j]));out.append(edge)
            labels[i],labels[j]=edge
        layers.append(sorted(out))
    assert labels==list(range(27))
    return layers

def digest(net):
    return hashlib.sha256(json.dumps(net,separators=(',',':')).encode()).hexdigest()

def probe(args):
    h,rank,core,samples=args
    r=job((rank,core,samples,6))
    r['frame']=h;r.pop('seed_inputs')
    return r

if __name__=='__main__':
    core,_=setup(); data={}
    for a,b in [(0,0),*itertools.combinations(range(27),2)]:
        net=frame(core,a,b); h=digest(net)
        if h not in data:
            assert counterexample(27,net) is None
            data[h]=dict(seed=[a,b],maps=[])
        data[h]['maps'].append([a,b])
    identity=digest(frame(core,0,0))
    panel=[identity]+sorted(set(data)-{identity})[:32]
    (here/'frames.json').write_text(json.dumps(dict(identity=identity,images=data,panel=panel)))
    rows=json.loads((here/'augment.json').read_text())
    samples={r['rank']:r['seed_inputs']+[x['input'] for x in r['history']] for r in rows}
    todo=[(h,rank,frame(core,*data[h]['seed']),samples[rank]) for h in panel for rank in range(28)]
    with ProcessPoolExecutor(3,mp_context=get_context('fork')) as ex,gzip.open(here/'frame_panel.jsonl.gz','wt') as f:
        counts=Counter()
        for r in ex.map(probe,todo,chunksize=2):
            f.write(json.dumps(r)+'\n');counts[r['status']]+=1
    print(len(data),len(todo),counts)
