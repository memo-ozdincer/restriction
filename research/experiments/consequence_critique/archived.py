import gzip
import json
from pathlib import Path
here=Path(__file__).parent
base=here.parent/'consequence_circuit'
def load(file):
    return json.load(gzip.open(base/file))
compiled={(r['panel'],r['root'],r['proposal']):len(r['retime']['seq']) for r in load('five.json.gz')['rows']}
gold=load('portfolio_rows.json.gz')
fresh=load('fresh.json.gz')['cells']['50']['rows']
rows=[]
for name,panel in [('gold',[gold[50*i:50*(i+1)] for i in range(100)]),('fresh',fresh)]:
    for k in [8,50]:
        first=[];allc=[]
        for i,group in enumerate(panel):
            raw=[(len(r['seq']),j) for j,r in enumerate(group[:k]) if (name,i,j) in compiled]
            j=min(raw)[1]
            first.append(compiled[name,i,j])
            allc.append(min(compiled[name,i,j] for _,j in raw))
        rows.append(dict(panel=name,k=k,winner_first=sum(first)/100,all_compiled=sum(allc)/100,benefit_roots=sum(a<b for a,b in zip(allc,first))))
(here/'archived.json').write_text(json.dumps(rows,indent=1)+'\n')
print(rows)
