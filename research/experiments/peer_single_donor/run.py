import argparse,copy,hashlib,json,time
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import baseline as r
SEEDS=r.SEEDS
DONOR={s:SEEDS[(i+1)%len(SEEDS)] for i,s in enumerate(SEEDS)}
ARMS=['own','single','pool']
def matched(seed,sources):
    raw=[defaultdict(lambda:defaultdict(list)) for _ in ARMS]
    for s,rows,_,_ in sources:
        for root,d,state,pre,suf in rows:
            for arm,yes in enumerate((s==seed,s==DONOR[seed],s!=seed)):
                if yes:raw[arm][root][d].append((state,pre))
    out=[defaultdict(dict) for _ in ARMS];rng=np.random.default_rng(seed+713)
    info=[]
    for root in r.TRAIN:
        ds=sorted(set(raw[0][root])&set(raw[1][root])&set(raw[2][root]))
        for d in ds:
            lists=[x[root][d] for x in raw];k=min(map(len,lists))
            for arm,v in enumerate(lists):out[arm][root][d]=[v[i] for i in rng.choice(len(v),size=k,replace=False)]
            states=[set(v[0] for v in x[root][d]) for x in out]
            info.append(dict(root=int(root),depth=int(d),count=k,raw_counts=list(map(len,lists)),unique=list(map(len,states)),new_vs_own=[len(v-states[0]) for v in states]))
    return out,info
def cm(seed):
    p=r.Pol(seed);r.phase(p,seed,0,r.PRE,'ordinary')
    expected=next(x['digest'] for x in DATA['pre'] if x['seed']==seed)
    assert p.digest()==expected,(seed,p.digest(),expected)
    return seed,p
def worker(arg):
    seed,p,arm,bank=arg;q=copy.deepcopy(p)
    t,h=r.phase(q,seed,r.PRE,r.PRE+r.POST,arm,bank)
    val=r.exact(q)
    return dict(seed=seed,mode=arm,digest=p.digest(),tot=t,restore=h,values=val.tolist(),weights=[w.tolist() for w in q.w])
def main():
    global DATA
    a=argparse.ArgumentParser();a.add_argument('--source',type=Path,required=True);a.add_argument('--out',type=Path,required=True);args=a.parse_args()
    DATA=json.loads(args.source.read_text());r.setup('sliding')
    assert r.TRAIN.tolist()==DATA['train'];assert r.TEST.tolist()==DATA['test']
    r.LOOKUP={s:i for i,s in enumerate(r.ST)}
    import multiprocessing as mp
    start=time.monotonic()
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as pool:common=list(pool.map(cm,SEEDS))
    jobs=[];info={}
    for s,p in common:
        b,info[str(s)]=matched(s,DATA['source'])
        for i,arm in enumerate(ARMS):jobs.append((s,p,arm,b[i]))
    with ProcessPoolExecutor(12,mp_context=mp.get_context('fork')) as pool:res=list(pool.map(worker,jobs))
    for s in SEEDS:
        x=[v for v in res if v['seed']==s]
        assert x[0]['restore']==x[1]['restore']==x[2]['restore']
    args.out.write_text(json.dumps(dict(seconds=time.monotonic()-start,source_hash=hashlib.sha256(args.source.read_bytes()).hexdigest(),donor=DONOR,train=DATA['train'],test=DATA['test'],support=info,results=res),separators=(',',':')))
if __name__=='__main__':main()
