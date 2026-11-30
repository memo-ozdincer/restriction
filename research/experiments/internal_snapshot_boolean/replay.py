"""Independent reload of all saved policies; no training. Fresh root-op diagnostics."""
import argparse,json
from pathlib import Path
import numpy as np
import run

def infer(P,bs,t):
    out=[]
    rng=np.random.default_rng(987)
    for i in range(0,len(bs),32):
        x,ch,_,root,y=run.pack(bs[i:i+32])
        p,_,_=run.forward(P,x,ch,root,None,t,rng,0,False)
        out.extend(np.where(y==1,p,1-p))
    return np.array(out)

def main(src,out):
    data={}
    for path in sorted(Path(src).glob('*-4[2-5].json')):
        r=json.loads(path.read_text());data[path.stem]=r
    assert len(data)==16
    banks={name:run.make_batch(np.random.default_rng(seed),128,lo,hi,shape,ops) for name,seed,lo,hi,shape,ops in (
      ('same',90101,1,3,'full',run.OPS),('deeper',90102,4,5,'full',run.OPS),('deep',90103,6,6,'full',run.OPS),
      ('skew',90104,8,12,'skew',run.OPS),('xor_skew',90105,8,12,'skew',('xor',)),('xor_short',90106,1,3,'full',('xor',)))}
    checks=0;issues=[];max_delta=0
    fresh=run.make_batch(np.random.default_rng(91101),1024,1,3,'full',run.OPS)
    rootop=np.array([np.argmax(x[r]) for x,_,_,r,_ in fresh])
    xor_short=run.make_batch(np.random.default_rng(91102),512,1,1,'full',('xor',))
    # Exact depth-one XOR truth table: all four input pairs, no balancing variance.
    rng=np.random.default_rng(91103);truth_table=[run.compile_expr(('xor',i,j),rng) for i in (0,1) for j in (0,1)]
    diag={}
    for name,r in data.items():
        P={k:np.array(v,'f') for k,v in r['weights'].items()}
        for split,bs in banks.items():
            for tick in (6,9,12,18,24):
                a=run.evaluate(P,bs,tick);b=r['eval'][split][str(tick)]
                d=abs(a['exact_mean_success']-b['exact_mean_success']);max_delta=max(max_delta,d);checks+=1
                if a['wins']!=b['wins'] or d>1e-6:issues.append([name,split,tick,a,b])
        p=infer(P,fresh,6);p1=infer(P,xor_short,6)
        tt=infer(P,truth_table,6)
        diag[name]={'root_op':{op:dict(n=int((rootop==k).sum()),mean=float(p[rootop==k].mean())) for k,op in enumerate(run.OPS,2)},
                    'fresh_depth_one_xor':float(p1.mean()),'xor_truth_pair_correct_probs':tt.tolist()}
    result={'checked':checks,'max_probability_difference':max_delta,'discrepancies':issues,'diagnostic':diag,
            'fresh_bank_seeds':[91101,91102,91103]}
    Path(out).write_text(json.dumps(result,indent=2)+'\n')
    print('checked',checks,'discrepancies',len(issues),'max_delta',max_delta)
    for m in run.MODES:
        parts=[diag[f'{m}-{s}'] for s in range(42,46)]
        print(m,{op:round(100*np.mean([z['root_op'][op]['mean'] for z in parts]),2) for op in run.OPS},
              'depth1 XOR',round(100*np.mean([z['fresh_depth_one_xor'] for z in parts]),2),
              'xor tt:',np.array([z['xor_truth_pair_correct_probs'] for z in parts]).round(3).tolist())
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('output');a=p.parse_args();main(a.source,a.output)
