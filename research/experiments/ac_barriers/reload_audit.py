import argparse, json, hashlib
from pathlib import Path
import numpy as np
import run as r
from graph import *

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--results',type=Path,required=True);args=ap.parse_args()
    pathdir=args.results
    bankrec=json.loads((pathdir/'bank.json').read_text())
    r.CAP=11;r.ST,r.T,r.L=graph(11)
    assert hashlib.sha256(r.T.tobytes()).hexdigest()==bankrec['transition_sha256']
    r.BANK,r.D,r.LOW=make_bank(r.ST,r.T,r.L,11)
    assert r.BANK==bankrec['tasks']
    r.F=r.encode(r.ST)
    audit={'independent_stored_rollouts':0,'stored_successes':0,'fresh':[]}
    for seed in [42,43,44,45]:
        doc=json.loads((pathdir/f'seed{seed}.json').read_text())
        for arm in ['ordinary','branch','shape']:
            for q in doc['arms'][arm]['evaluation']:
                for k in ['win','fail']:
                    ex=q.get(k+'_example')
                    if ex is None:continue
                    p=replay(r.ST[q['root']],ex,11)
                    assert (length(p)==2)==(k=='win')
                    audit['independent_stored_rollouts']+=1
                    audit['stored_successes']+=k=='win'
            policy=r.Policy(seed)
            with np.load(pathdir/f'seed{seed}-{arm}.npz') as z:
                policy.w=[z[f'w{i}'] for i in range(4)]
            rows=r.evaluate([policy],[q for q in r.BANK if q['split']=='test'],256,64,91331+seed,keep=True)
            audit['fresh'].append({'seed':seed,'arm':arm,'rows':rows})
    (pathdir/'reload_audit.json').write_text(json.dumps(audit,indent=2))
if __name__=='__main__':main()
