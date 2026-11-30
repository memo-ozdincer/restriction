"""Re-evaluate archived final policies at native4 and 256/512 using fixed banks."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import base,bigint

def main(a):
    p=Path(a.directory);errors=[];n=0;maxdelta=0.;rows=[]
    for m in sorted(p.glob('*.json')):
        r=json.loads(m.read_text())
        if 'weights' not in r:continue
        w={k:np.array(v,'f') for k,v in r['weights'].items()};N=r['eval_n']
        fresh=base.evaluate(w,5,'random',[4],N,120000)['4']
        bank=bigint.make_bank(256,'random',N//2,120256)
        x,y,sums,u,h=bank
        result=next(bigint.unroll(w,x,(512,)))[1]
        z=bigint.score(result,x,y,sums,u)
        for k,got,old in [('N4',fresh,r['eval']['5-random']['4']),('L256',z,r['eval']['256']['512']['random'])]:
            maxdelta=max(maxdelta,abs(got['exact']-old['exact']));n+=1
            if got['sampled']!=old['sampled'] or got['greedy']!=old['greedy'] or abs(got['exact']-old['exact'])>1e-6:
                errors.append((m.name,k,got['sampled'],old['sampled'],got['greedy'],old['greedy'],got['exact'],old['exact']))
        assert h==r['eval']['256']['512']['random']['bank_sha256']
        rows.append(dict(file=m.name,file_sha256=hashlib.sha256(m.read_bytes()).hexdigest(),
                         native4=fresh['exact'],long256=z['exact']))
    out=dict(panels=n,max_probability_diff=maxdelta,discrepancies=errors,rows=rows)
    Path(a.out).write_text(json.dumps(out,indent=2)+'\n');print(out['panels'],out['max_probability_diff'],out['discrepancies'])
    assert not errors
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--out',required=True);main(p.parse_args())
