import merge_loop as m
import numpy as np,json
from pathlib import Path
def main():
    m.setup();rows=[]
    for seed in m.SEEDS:
        def load(name):
            p=m.init(seed)
            with np.load(m.CHECKPOINTS/f'seed{seed}-{name}.npz') as z:p.w=[z[f'w{i}'].copy() for i in range(4)]
            return p
        a,b=load('ordinary'),load('branch');trunk=m.init(seed);head=m.init(seed)
        trunk.w=b.w[:2]+a.w[2:];head.w=a.w[:2]+b.w[2:]
        p,q=m.probs(a),m.probs(b);geo=np.sqrt(p*q);geo/=geo.sum(1,keepdims=True)
        cases={'ordinary':p,'branch':q,'weight_mean':m.probs(m.means(a,b)),'trunk':m.probs(trunk),'head':m.probs(head),'prob_mean':(p+q)*.5,'logit_mean':geo}
        for name,z in cases.items():
            d=m.exact(z);rows.append(dict(seed=seed,arm=name,**d));print(seed,name,d['groups']['test_canonical_nonrep'],flush=True)
    (Path(__file__).parent/'merge_frozen_broad.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
