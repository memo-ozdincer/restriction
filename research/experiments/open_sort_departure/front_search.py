import gzip,json
from time import monotonic
from multiprocessing import get_context
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from augment import Patch,here,counterexample

def test(args):
    net,n,depth,cap,rank,seeds=args
    p=Patch(net,n,rank,cap)
    for x in seeds:p.example(x)
    trace=[]
    for _ in range(40):
        ok,network=p.proposal(5000)
        if ok is not True:break
        x=counterexample(n,network)
        inserted=[[t,e] for t,(layer,(fixed,_,_)) in enumerate(zip(network,p.layers)) for e in layer if e not in fixed]
        trace.append(dict(input=x,added=inserted))
        if x is None:break
        p.example(x)
        if p.s.accum_stats()['conflicts']>=30000:
            ok=None;break
    else:ok=None
    stats=p.s.accum_stats();p.s.delete()
    return dict(n=n,depth=depth,cap=cap,rank=rank,status='unknown' if ok is None else 'sorted' if ok else 'unsat',trace=trace,stats=stats)

if __name__=='__main__':
    catalog=json.loads((here/'frontiers.json').read_text())['pairs']
    work={}
    todo=[]
    for pair in catalog:
        core=pair['core']; net=core['network']; n=core['width']+1;d=core['depth']
        assert counterexample(n-1,net) is None
        work[n,d]=net
        todo.extend((net,n,d,pair['next_gates']-core['gates']-1,rank,[]) for rank in range(n))
    with ProcessPoolExecutor(4,mp_context=get_context('fork')) as ex:
        rows=list(ex.map(test,todo))
        with gzip.open(here/'front_record.json.gz','wt') as f:json.dump(rows,f)
        print('record',Counter(r['status'] for r in rows),flush=True)
        status={(n,d):{r['status'] for r in rows if r['n']==n and r['depth']==d} for (n,d) in work}
        todo=[(work[r['n'],r['depth']],r['n'],r['depth'],r['cap']+1,r['rank'],[h['input'] for h in r['trace']])
               for r in rows if status[r['n'],r['depth']]=={'unsat'}]
        controls=list(ex.map(test,todo))
        with gzip.open(here/'front_match.json.gz','wt') as f:json.dump(controls,f)
        print('match',Counter(r['status'] for r in controls))
