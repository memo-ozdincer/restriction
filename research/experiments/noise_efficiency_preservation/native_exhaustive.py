"""Evaluate all 2048 width5 input words and exact expected success."""
import argparse,itertools,json
from pathlib import Path
import numpy as np
import base
def make_bank():
    a=[];b=[];c=[]
    for aa in itertools.product(range(2),repeat=5):
      for bb in itertools.product(range(2),repeat=5):
        for ci in (0,1):a.append(aa);b.append(bb);c.append(ci)
    x=np.zeros((len(a),6,4),'f');x[:,1:,0]=a;x[:,1:,1]=b;x[:,0,2]=1;x[:,0,3]=c
    y=np.array([[(base.scalar_value(z)>>i)&1 for i in range(6)] for z in x],int)
    return x,y
def main(args):
    x,y=make_bank();out={}
    for f in sorted(Path(args.directory).glob('*.json')):
        d=json.loads(f.read_text())
        if 'weights' not in d:continue
        w={k:np.array(v,'f') for k,v in d['weights'].items()};row={}
        for t in (4,6,32):
            p,_,_=base.forward(w,x,t);q=np.where(y,p,1-p).astype('d')
            greedy=(p>.5)
            assert np.array_equal(np.all(greedy==y,axis=1),[base.verify(a,b) for a,b in zip(x,greedy)])
            row[str(t)]={'exact_uniform':float(np.prod(q,axis=1).mean()),'greedy':int(np.all(greedy==y,axis=1).sum())}
        out[f.stem]=row
    Path(args.out).write_text(json.dumps(out,indent=2)+'\n')
    for k,v in out.items():print(k,v['4']['exact_uniform'],v['6']['exact_uniform'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--out',required=True);main(p.parse_args())
