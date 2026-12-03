import gzip
import json
from fractions import Fraction
from pathlib import Path

original=Path('../code_trade_probe')
def load(name):
    return json.loads((original/name).read_text())
def selected(scores,exact,count):
    cutoff=sorted(scores.values(),reverse=True)[count-1]
    above=[m for m in scores if scores[m]>cutoff]
    tied=[m for m in scores if scores[m]==cutoff]
    alpha=Fraction(count-len(above),len(tied))
    p=(sum(exact[m] for m in above)+alpha*sum(exact[m] for m in tied))/count
    return dict(cutoff=float(cutoff), taken=len(above), tied=len(tied), probability=str(p),
                percent=round(float(p)*100,4), strict=above, boundary=tied)
if __name__=='__main__':
    data=load('blind_exact.json')['rows']
    exact={r['move']:Fraction(r['p']) for r in data}
    degree={r['move']:r['degree'] for r in data}
    with gzip.open(original/'blind_paths.jsonl.gz','rt') as f:
        trajectories=[json.loads(line) for line in f]
    assert set(exact)=={r['move'] for r in trajectories}
    all_scores=[]
    k=len(exact)//10
    for cap in range(31,41):
        for runs in [1,4,8,16,32]:
            scores={r['move']:sum(len(path[:cap])==cap for path in r['paths'][:runs]) for r in trajectories}
            all_scores.append(dict(cap=cap,runs=runs,**selected(scores,exact,k)))
    res=dict(rows=all_scores,degree=selected(degree,exact,k),oracle=selected(exact,exact,k),
             blind=str(sum(exact.values())/len(exact)))
    Path('scores.json').write_text(json.dumps(res)+'\n')
    print([(r['cap'],r['percent']) for r in all_scores if r['runs']==32])
    print('degree/oracle',res['degree']['percent'],res['oracle']['percent'])
