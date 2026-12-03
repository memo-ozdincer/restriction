"""Necessary reachability census for embedding a 28-channel circuit into 29 channels."""
import json
from collections import Counter
from pathlib import Path
here=Path(__file__).resolve().parent

def analyze(network):
    n=28
    masks={1<<n: (1,())}
    history=[]
    for layer in network:
        pairs=[(1<<i)|(1<<j) for i,j in layer]
        free=sorted(set(range(n))-{v for ab in layer for v in ab})
        nxt={}
        for mask,(count,path) in masks.items():
            base=mask
            for duo in pairs:
                if mask&duo: base|=duo
            for choice in [None,*free]:
                new=base if choice is None else base|(1<<choice)
                old=nxt.get(new)
                nxt[new]=((old[0] if old else 0)+count,old[1] if old else path+(choice,))
        masks=nxt
        history.append(dict(nodes=len(masks),paths=sum(p[0] for p in masks.values()),
                            maximum=max(x.bit_count() for x in masks)))
    best=max(masks,key=int.bit_count)
    return dict(history=history,covered=best.bit_count(),covered_wires=[j for j in range(n+1) if best>>j&1],
                witness=masks[best][1], full_paths=masks.get((1<<(n+1))-1,(0,))[0])
if __name__=='__main__':
    nets=[json.loads((here.parent/'sort28_window/network.json').read_text())]
    nets += [r['network'] for r in json.loads((here/'28neutral.json').read_text())['found']]
    rows=[analyze(net) for net in nets]
    print([(r['covered'],r['history'][-1],r['full_paths']) for r in rows],flush=True)
    (here/'extension.json').write_text(json.dumps(rows,indent=1))
