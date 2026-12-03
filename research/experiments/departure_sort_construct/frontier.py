import json,itertools,random,sys,subprocess,gzip,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
here=Path(__file__).resolve().parent; base=here.parent/'sort28_window'
sys.path.insert(0,str(base))
from probe import execute
from split_sat import split
n=28
official=json.loads((base/'network.json').read_text())
initial=next(s['states'] for s in json.loads((base/'cones.json').read_text()) if s['prefix']==7)
def witness(r):
    name,seed,layer,cap=r
    words=sorted({execute(x,[layer]) for x in initial})
    rows=[[] for _ in range(n+1)]
    for w in words:rows[w.bit_count()].append(w)
    out=[]
    for i in range(n):
        pos=rows[n-i];neg=rows[n-i-1]
        forbidden=[]
        for mode in ['AND','OR']:
            found=split(pos,neg,cap,mode)
            if found is not None:break
            forbidden.append(mode)
        out.append(int(len(forbidden)<2))
    return dict(group=name,seed=seed,layer=layer,count=len(words),passing=sum(out),bits=out,cap=cap)
if __name__=='__main__':
    intext=' '.join(map(str,[len(initial),*initial]))
    lines=subprocess.check_output(['/tmp/rrl-frontier'],input=intext,text=True).splitlines()
    groups=[{} for _ in range(3)];lineage=[]
    for line in lines:
        mode,seed,size,*edges=line.split();mode,seed,size=map(int,[mode,seed,size])
        layer=[list(map(int,e.split(','))) for e in edges]
        words=tuple(sorted({execute(x,[layer]) for x in initial}));assert len(words)==size
        groups[mode].setdefault(words,(seed,layer))
        lineage.append([mode,seed,size,layer])
    with gzip.open(here/'proposals.json.gz','wt') as f:json.dump(lineage,f)
    work=[('official',0,official[7],8),('positive',0,official[7],16)]
    for mode,g in enumerate(groups):
        order=sorted(g,key=lambda w:(len(w),g[w][0]))
        rnd=random.Random(421+mode)
        keys=list(dict.fromkeys(order[:32]+rnd.sample(order,min(16,len(order)))))
        print(mode,len(g),min(map(len,g)),len(keys),flush=True)
        work += [(mode,*g[w],8) for w in keys]
    with ProcessPoolExecutor(6,mp_context=get_context('fork')) as ex: results=list(ex.map(witness,work))
    (here/'frontier.json').write_text(json.dumps(results))
    assert results[1]['passing']==28
    for mode in ['official','positive',0,1,2]:
        rr=[r for r in results if r['group']==mode]
        best=max(rr,key=lambda r:r['passing']);print(mode,len(rr),best['passing'],best['count'],best['seed'],flush=True)
