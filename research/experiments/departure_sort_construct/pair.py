from pathlib import Path
import sys,json,time
from pysat.card import CardEnc,EncType
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

here=Path(__file__).resolve().parent
base=here.parent/'sort28_window'
sys.path.insert(0,str(base))
sys.path.insert(0,str(here.parent/'moonshot_council_20261203/optimization_pilot'))
from probe import counterexample, execute
from sorting_repair import SAT
net=json.loads((base/'network.json').read_text())

def search(args):
    net,n,w,limit = args
    s=SAT(n,net[:w],net[w+2:])
    cap=sum(map(len,net[w:w+2]))-1
    card=CardEnc.atmost([v for es,_ in s.layers for v in es.values()],cap,top_id=s.v,encoding=EncType.seqcounter)
    s.v=card.nv
    for c in card.clauses:s.add(c)
    t=time.monotonic()
    rows=[]
    for _ in range(50):
        sat,repl=s.candidate(limit)
        if sat is not True: break
        cand=net[:w]+repl+net[w+2:]
        x=counterexample(n,cand)
        rows.append(dict(layers=repl,input=x))
        if x is None:break
        s.add_row(x)
        # Binary complement and reflection form a valid additional test input regardless of candidate symmetry.
        reflected=((1<<n)-1)^int(f'{x:0{n}b}'[::-1],2)
        s.add_row(reflected)
    status='unsat' if sat is False else ('unknown' if sat is None else ('sorted' if rows[-1]['input'] is None else 'iteration_cap'))
    result=dict(start=w+1,status=status,history=rows,seconds=time.monotonic()-t,stats=s.solver.accum_stats(),cap=cap)
    s.solver.delete()
    return result

if __name__=='__main__':
    assert counterexample(28,net) is None
    smoke=search(([[(0,1)],[(0,1)]],2,0,10000));assert smoke['status']=='sorted'
    with ProcessPoolExecutor(4,mp_context=get_context('fork')) as ex:
        for result in ex.map(search,[(net,28,w,3500) for w in range(12)]):
            (here/f"pair{result['start']:02d}.json").write_text(json.dumps(result))
            print(result['start'],result['status'],round(result['seconds'],3),flush=True)
