import json
from pathlib import Path
from collections import Counter, defaultdict

ROOT=Path(__file__).resolve().parents[1]
def lookup(lines,var,budget=None,future=False):
    writes=[s.split(' = ') for s in lines]
    initial=dict(writes[:3])
    pos=len(writes)
    trace=[]
    seen=set()
    while True:
        idx=next(i for i in range(pos-1,-1,-1) if writes[i][0]==var)
        _,rhs=writes[idx]
        trace.append((idx,var,rhs))
        if rhs.isdigit():
            return int(rhs),trace
        if budget==0 or (future and (idx,var) in seen):
            return int(initial[var]),trace
        if budget is not None:budget-=1
        seen.add((idx,var))
        var=rhs
        pos=len(writes) if future else idx

def main():
    cases=json.loads((ROOT/'test.json').read_text())
    scores={}
    for tag in ('base-0','full-192','sealed-192'):
        vis='sealed' if tag=='sealed-192' else 'full'
        scores[tag]={(r['id'],r['version'],r['var'],r['add']):r['correct']
                     for r in map(json.loads,(ROOT/'results'/f'eval-{tag}.jsonl').read_text().splitlines())
                     if r['split']=='test' and r['visibility']==vis}
    rows=[]
    for c in cases:
        for j,v in enumerate('xyz'):
            if j not in c['changed']:continue
            for a in (0,1):
                chain=[]
                answers=[]
                methods=defaultdict(list)
                for version,lines in enumerate(c['programs']):
                    y,trace=lookup(lines,v)
                    assert y==c['states'][version][j]
                    chain.append(trace);answers.append(y+a)
                    for k in range(5):
                        pred,_=lookup(lines,v,k)
                        methods[f'budget{k}'].append(pred==y)
                    methods['final_ref'].append(lookup(lines,v,future=True)[0]==y)
                    for tag,bank in scores.items():
                        methods[tag].append(bank[(c['id'],version,j,a)])
                rows.append(dict(id=c['id'],var=v,add=a,answers=answers,chains=chain,
                                 depth=len(chain[0])-1,correct={k:all(t) for k,t in methods.items()}))
    summary={}
    for depth in sorted({r['depth'] for r in rows}):
        sub=[r for r in rows if r['depth']==depth]
        summary[depth]=dict(n=len(sub),correct={k:sum(r['correct'][k] for r in sub) for k in sub[0]['correct']})
    out=dict(summary=summary,rows=rows)
    (Path(__file__).with_name('results.json')).write_text(json.dumps(out,indent=2)+'\n')
    print(summary)
if __name__=='__main__':
    main()
