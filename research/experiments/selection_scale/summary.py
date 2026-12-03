import gzip
import json
from pathlib import Path
from statistics import mean
D=Path(__file__).resolve().parent
def scores(root,arm):
    rows=root[arm]['rows']; j=root[arm]['indexes']
    return {key:len(rows[j[key]]['opt']) for key in ('winner8','ties8','all8','winner50')}|{'raw50':len(rows[j['winner50']]['seq']), 'calls8':sum(v.get('calls',0) for v in rows[:8]),'calls50':sum(v.get('calls',0) for v in rows),'solved8':sum('seq' in v for v in rows[:8])}
def main():
    data=json.load(gzip.open(D/'routes.json.gz'))
    add=D/'matched.json.gz'
    if add.exists():
        extras=json.load(gzip.open(add))
        for width,more in zip(data['result'],extras):
            for root,row in zip(width['roots'],more): root['matched_pmh']=row
    cells=[]
    for width in data['result']:
        for cat in ['all','Rare','Medium','Overcooked']:
            roots=[r for r in width['roots'] if cat=='all' or r['name']==cat]
            for method in [m for m in ['learned','pmh','matched_pmh'] if m in roots[0]]:
                sc=[scores(r,method) for r in roots]; n=len(sc)
                row=dict(n=width['n'],kind=cat,method=method,N=n,**{k:mean(r[k] for r in sc) for k in sc[0]},
                         strict_longer=sum(r['ties8']>r['all8'] for r in sc),
                         crossover=[sum(int((r['all8']>r['winner50'])-(r['all8']<r['winner50']))==q for r in sc) for q in (-1,0,1)])
                cells.append(row)
                if cat=='all':print(row)
    (D/'summary.json').write_text(json.dumps(cells,indent=1)+'\n')

if __name__=='__main__':main()
