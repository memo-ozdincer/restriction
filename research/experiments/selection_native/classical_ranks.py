import gzip
import json
from pathlib import Path

root=Path(__file__).parent
results={}
for arch in ['arm','amd']:
    with gzip.open(root.parent/'selection_review'/f'bp-{arch}.json.gz') as source:
        bank=json.load(source)
    rows=[]
    for i in range(100):
        opts=[(len(bank['paths'][k][0]),len(bank['assembly'][f'bp{k}'])) for k in range(8*i,8*i+8)]
        low=min(s for s,m in opts)
        shortlist=min(m for s,m in opts if s==low)
        best=min(m for s,m in opts)
        rows.append(dict(id=i,options=opts,premium=shortlist-best))
    results[arch]=dict(strict=sum(row['premium']>0 for row in rows),
                       forgone_instructions=sum(row['premium'] for row in rows),rows=rows)
(root/'classical_ranks.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
print({k:(v['strict'],v['forgone_instructions']) for k,v in results.items()})
