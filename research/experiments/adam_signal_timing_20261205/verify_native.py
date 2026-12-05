"""Independent exact argmax and conditional-probability replay using original float32 probabilities."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import numpy as np
from run import TICKS,KEYS,panel,c

def check(args):
    name,info=args
    with np.load(Path('weights')/(name+'.npz')) as f:P={k:f[k] for k in KEYS}
    with np.load(Path('outcomes')/(name+'.npz')) as f:raw=dict(f)
    banks,_=panel(25120501,128)
    banks['short']=c.bank(25120503,64,2,1,2)
    result={};err=0;count=0;node_ticks=0
    for bname,boards in banks.items():
        ticks=[6] if bname=='short' else TICKS
        all_g=[]
        for i,t in enumerate(ticks):
            whole=[]
            for j in range(0,len(boards),32):
                bs=boards[j:j+32]; rows=np.arange(len(bs)); nb,mask,x=c.pack(bs)
                pos=[b.root for b in bs];w=np.ones(len(bs),bool);routes=[[] for b in bs]
                for branch in range(2):
                    cand=np.asarray([[p[0] for p in b.options[k]] for b,k in zip(bs,pos)])
                    ac=np.array([c.true_next(b,k) for b,k in zip(bs,pos)])
                    pr,*_=c.forward(P,nb,mask,x,pos,cand,np.full(len(bs),t),t,None,cache=False)
                    cond=pr[rows,ac]
                    assert np.array_equal(cond,raw[bname][i,j:j+len(bs),branch])
                    win=pr.argmax(axis=1)==ac
                    w &=win
                    recovered=np.where(cond==.5,ac==0,cond>.5)
                    err+=int((win!=recovered).sum());count+=len(bs)
                    pp=[b.options[k][a] for b,k,a in zip(bs,pos,ac)]
                    for tr,path in zip(routes,pp):tr.extend(path)
                    pos=[path[-1] for path in pp]
                    node_ticks+=t*sum(len(b.adj) for b in bs)
                assert all(c.explicit_replay(b,tr) for b,tr in zip(bs,routes))
                whole.extend(w.tolist())
            all_g.append(float(np.mean(whole)))
        result[bname]=all_g
    return name,dict(greedy=result,reconstructed_argmax_discrepancies=err,
                     checked_conditionals=count,active_node_ticks=node_ticks)

if __name__=='__main__':
    from run import digest
    inventory=json.loads(Path('inventory.json').read_text())
    with ProcessPoolExecutor(max_workers=len(inventory)) as p:
        out=dict(p.map(check,inventory.items()))
    Path('native_greedy.json').write_text(json.dumps(out,indent=1))
    print(sum(v['reconstructed_argmax_discrepancies'] for v in out.values()),
          'reconstruction discrepancies of',sum(v['checked_conditionals'] for v in out.values()))
