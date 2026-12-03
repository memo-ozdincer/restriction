import collections
import gzip
import json
import sys
from pathlib import Path

def load(name):
    with gzip.open(name+'.jsonl.gz','rt') as f:
        return [json.loads(line) for line in f]

def trigger(r):return r['trigger']>=0
def short(r):return trigger(r) and r['remaining']==0 and r['flips']-r['trigger']<=64
def hit(r):return r['remaining']==0

def report(rows):
    arms=[[r for r in rows if r['arm']==a] for a in range(4)]
    output=dict(attempts=len(arms[0]),trigger=sum(map(trigger,arms[0])),near=sum(r['two_flip']>0 for r in arms[0]))
    stats=[]
    for a in arms:
        for r,b in zip(a,arms[0]):
            assert (r['formula'],r['seed'],r['pre'],r['two_flip'],r['native'])==(b['formula'],b['seed'],b['pre'],b['two_flip'],b['native'])
        entry=dict(short=sum(map(short,a)),solved=sum(map(hit,a)),flips=sum(r['flips'] for r in a),min_score_mean=sum(r['best'] for r in a)/len(a))
        for name,fn in [('short',short),('final',hit)]:
            delta=collections.Counter()
            up=down=0
            for r,b in zip(a,arms[0]):
                d=int(fn(r))-int(fn(b)); delta[r['formula']]+=d
                up+=d==1; down+=d==-1
            entry[name+'_delta_by_formula']=delta
            entry[name+'_paired']=[up,down]
        stats.append(entry)
    output['arms']=stats
    return output
if __name__=='__main__':
    st=sys.argv[1]
    out=report(load(st))
    if st=='discovery':
        out['selected']=max(range(3),key=lambda i:out['arms'][i]['short'])
    else:
        out['selected']=json.loads(Path('discovery-summary.json').read_text())['selected']
    Path(st+'-summary.json').write_text(json.dumps(out,indent=2)+'\n')
    print(st,out['trigger'],out['near'],[(a['short'],a['solved'],a['flips']) for a in out['arms']],out['selected'])
