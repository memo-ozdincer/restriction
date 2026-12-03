from pathlib import Path
import gzip,json
from fractions import Fraction
from itertools import product
import numpy as np
root=Path(__file__).resolve().parent
pfile=root.parent/'code_trade_probe'/'blind_exact.json'
q={r['move']:float(Fraction(r['p'])) for r in json.loads(pfile.read_text())['rows']}
qs=np.array([q[w] for w in sorted(q)])
records=[]
for prior,seed in product([0,33,36,40],range(4)):
    stem=f'recover-{prior}-{seed}'
    with gzip.open(root/(stem+'.txt.gz'),'rt') as f: log=np.loadtxt(f)
    act=np.frombuffer(gzip.decompress((root/(stem+'.dat.gz')).read_bytes()),dtype='<u2')
    assert len(act)==65536 and np.allclose(log[:,1:].sum(1),1)
    if prior:
        with gzip.open(root.parent/'departure_censored'/f'train-{prior}-{seed}.txt.gz','rt') as f:
            t,*initial=list(f)[-1].split()
        assert np.allclose(np.array(initial,dtype=float),log[0,1:],rtol=1e-12,atol=1e-15)
    else:
        assert np.ptp(log[0,1:])<1e-14
    moves=act>>1; hits=act&1
    viable=np.array([q[int(w)]>0 for w in moves])
    assert np.all(viable[hits==1])
    earliest=np.flatnonzero(hits)
    curve=[dict(t=int(row[0]),strict=float(row[1:]@qs),support=float(row[1:][qs>0].sum())) for row in log]
    records.append(dict(seed=seed,prior=prior,wins=int(sum(map(int,hits))),
                        viable_picks=int(viable.sum()),first=int(earliest[0]+1) if len(earliest) else None,
                        curve=curve))
    print(prior,seed,records[-1]['wins'],records[-1]['viable_picks'],records[-1]['first'],
          round(100*curve[0]['strict'],5),round(100*curve[-1]['strict'],5))
(root/'results.json').write_text(json.dumps(records,indent=1)+'\n')
