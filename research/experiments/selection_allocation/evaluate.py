"""Replay fixed-proposal-budget allocation, deriving its prior solely on Gold8."""
import gzip
import hashlib
import json
import random
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).parent
EXP = HERE.parent
RULES = ['raw_winner_regret', 'median_relative_saving', 'relative_spread', 'consensus']

def load(path):
    with (gzip.open(path, 'rt') if path.suffix == '.gz' else path.open()) as f:
        return json.load(f)

def gold():
    original = load(EXP/'consequence_circuit/portfolio_rows.json.gz')
    raw = {(r['root'],r['index']):len(r['seq']) for r in original if r['solved'] and r['index']<8}
    refs = load(EXP/'consequence_circuit/five.json.gz')['rows']
    data = [[None for _ in range(8)] for _ in range(100)]
    for r in refs:
        if r['panel']=='gold' and r['proposal']<8:
            idx=r['root'],r['proposal']
            data[idx[0]][idx[1]]=(raw[idx],len(r['retime']['seq']))
    return data

def locked():
    rows=load(EXP/'consequence_critique/ties.json')['rows']
    data=[[None]*8 for _ in rows]
    for row in rows:
        for r in row['proposals']:
            data[row['root']][r['j']]=(r['raw'],r['compiled'])
    return data

def tours(panel):
    rows=load(EXP/'selection_transfer_tours'/(panel+'.json.gz'))['rows']
    return [[tuple(x[:2]) for x in row['8']] for row in rows]

def score(pilot):
    success=[p for p in pilot if p is not None]
    if not success:
        return [float('inf')]*4
    after=[f for _,f in success]
    best=min(after)
    first=min(success,key=lambda p:p[0])[1]
    return [(first-best)/best,statistics.median((a-b)/a for a,b in success),
            (statistics.median(after)-best)/best,
            (sum(abs(v-best)<=1e-6 for v in after)-1)/max(1,len(after)-1)]

def evaluate(data):
    costs=lambda d,n:min((x[1] for x in d[:n] if x is not None),default=101)
    before=[costs(d,4) for d in data]; six=[costs(d,6) for d in data]
    end=[costs(d,8) for d in data]; scores=[score(d[:4]) for d in data]
    order=list(range(len(data)));random.Random(901887).shuffle(order)
    half=len(data)//2; assert len(data)==half*2
    def arm(key):
        ids=sorted(order,key=key,reverse=True)[:half] if key else order[:half]
        chosen=set(ids)
        values=[end[i] if i in chosen else before[i] for i in range(len(data))]
        return dict(mean=statistics.mean(values),selected=sorted(ids),gain=sum(before)-sum(values),
                    vs_balanced=sum(six)-sum(values))
    gain=[a-b for a,b in zip(before,end)]
    arms={r:arm(lambda i:scores[i][j]) for j,r in enumerate(RULES)}
    arms['oracle']=arm(lambda i:gain[i]);arms['random_fixed']=arm(None)
    oracle=arms['oracle']['gain']
    for a in arms.values():
        a['fraction_of_oracle_gain']=a['gain']/oracle if oracle>0 else None
    return dict(cases=len(data),four=statistics.mean(before),six=statistics.mean(six),
                eight=statistics.mean(end),random_expectation=(sum(before)+sum(end))/(len(data)*2),
                half=len(data)//2,benefiting_roots=sum(x>1e-6 for x in gain),
                pilots_failed=sum(not any(d[:4]) for d in data),arms=arms,
                scores=scores,after_four=before,after_six=six,after_eight=end)

def main(mode):
    if mode=='calibrate':
        run=evaluate(gold())
        rule=min(RULES,key=lambda k:run['arms'][k]['mean'])
        (HERE/'calibration.json').write_text(json.dumps(dict(rule=rule,gold=run),indent=1)+'\n')
        print('frozen',rule,[(k,run['arms'][k]['mean']) for k in RULES])
        return
    rule=load(HERE/'calibration.json')['rule'];panels={}
    for name,source in [('cnot_locked',locked),('uniform_tsp',lambda:tours('uniform')),
                         ('clustered_tsp',lambda:tours('clustered'))]:
        r=evaluate(source());panels[name]=r
        print(name,r['four'],r['six'],r['random_expectation'],r['arms'][rule],r['arms']['oracle']['mean'])
    (HERE/'results.json').write_text(json.dumps(dict(frozen=rule,panels=panels),indent=1)+'\n')
if __name__=='__main__':main(sys.argv[1])
