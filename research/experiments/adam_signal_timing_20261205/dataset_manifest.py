"""Hash each regenerated input bank, including vertex, neighbor and action order."""
import hashlib
import json
from pathlib import Path
from run import panel,c


def fingerprint(boards):
    payload=json.dumps([vars(b) for b in boards],sort_keys=True,separators=(',',':')).encode()
    return {'n':len(boards),'sha256':hashlib.sha256(payload).hexdigest()}


if __name__=='__main__':
    test,d=panel(25120501,128)
    cal,_=panel(25120502,128)
    manifest=dict(test={k:fingerprint(v) for k,v in test.items()},
                  behavior={k:fingerprint(cal[k][:4]) for k in ('base','far')},
                  short=fingerprint(c.bank(25120503,64,2,1,2)),
                  isolated_fixture=dict(distances=list(range(2,17)),decoy_lengths=[6,6]))
    for idx,distances in enumerate(d):
        for key,delta in [('base',0),('far',2),('reverse',-2),('decoy',0),('perm',0)]:
            b=test[key][idx]
            seen={b.target:0};queue=[b.target]
            for u in queue:
                for v in b.adj[u]:
                    if v not in seen:seen[v]=seen[u]+1;queue.append(v)
            p=b.options[b.root][c.true_next(b,b.root)][-1]
            assert [seen[b.root],seen[p]]==[int(j)+delta for j in distances]
            assert len(seen)==len(b.adj)==len(test['base'][idx].adj)
    Path('dataset_manifest.json').write_text(json.dumps(manifest,indent=2))
