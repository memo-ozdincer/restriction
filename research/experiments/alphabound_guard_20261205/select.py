from itertools import combinations,product
from pathlib import Path
import json
import sys
import numpy as np

here=Path(__file__).resolve().parent
features=['all rows changed','permutation matrix','no singleton rows','zero diagonal','full diagonal',
          'total weight >= 2n','symmetric','involution','rank(M-I) == n','rank(M-I) <= 1',
          'BFJ attains max','F29 attains max','host attains max','h == n','h > n','changed rows == rank(M-I)']
def evaluate(rows,mask,value):
    subset=rows[(rows[:,0]&mask)==value]
    n,blocked,unsafe,tight=map(int,subset[:,1:5].sum(axis=0))
    def witness(col):
        vals=subset[:,col];vals=vals[vals>=0]
        return None if not len(vals) else int(min(vals))
    return dict(matches=n,failed_obligations=blocked,overestimates=unsafe,one_below=tight,
                refutation=witness(5),unsafe_matrix=witness(6))
if __name__=='__main__':
    width=int(sys.argv[1])
    data=np.loadtxt(here/f'gl{width}.tsv',dtype=int)
    if width==4:
        candidates=valid=0;best=None
        for k in range(1,4):
            for bits in combinations(range(len(features)),k):
                mask=sum(1<<i for i in bits)
                for signs in product((0,1),repeat=k):
                    value=sum(v<<i for i,v in zip(bits,signs))
                    r=evaluate(data,mask,value)
                    if not r['matches']:continue
                    candidates+=1
                    if r['failed_obligations']:continue
                    valid+=1
                    quality=(r['one_below'],r['matches'],-k)
                    if best is None or quality>best[0]:
                        best=(quality,dict(mask=mask,value=value,rule=[[features[i],v] for i,v in zip(bits,signs)],**r))
        print(json.dumps(dict(candidates=candidates,certified=valid,**best[1])))
    else:
        rule=json.loads((here/'frozen.json').read_text())
        print(json.dumps(evaluate(data,rule['mask'],rule['value'])))
