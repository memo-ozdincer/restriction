import gzip
import json
from collections import Counter
from pathlib import Path
from release import greedy, COMPAT, ALL, WORDS
root=Path(__file__).resolve().parent
prefix=json.loads((root/'one.json').read_text())['words'][:6]
active=ALL
for x in prefix: active &= COMPAT[x]
rows=[]
with gzip.GzipFile(str(root/'blind_paths.jsonl.gz'),'wb',mtime=0) as out:
    for x in WORDS:
        if not (active>>x)&1: continue
        paths=[greedy(prefix+[x],s) for s in range(32)]
        out.write((json.dumps(dict(move=x,seeds=list(range(32)),paths=paths),separators=(',',':'))+'\n').encode())
        rows.append(dict(move=x,degree=(active&COMPAT[x]).bit_count(),sizes=Counter(map(len,paths))))
(root/'blind_summary.json').write_text(json.dumps(rows,indent=2)+'\n')
print(len(rows),sum(r['sizes'][40] for r in rows),sum(r['sizes'][40]>0 for r in rows))
