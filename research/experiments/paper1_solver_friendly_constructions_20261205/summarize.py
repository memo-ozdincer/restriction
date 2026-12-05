import gzip,json
from pathlib import Path
P=Path(__file__).parent;d=json.load(gzip.open(P/'results.json.gz','rt'))
s={}
for panel in sorted(set(r['panel'] for r in d['test'])):
 a=[r for r in d['test'] if r['panel']==panel]
 s[panel]={'N':len(a),'base':sum(r['base'] for r in a)/len(a)}
 for m in a[0]['methods']:
  s[panel][m]={'mean':sum(r['methods'][m]['score'] for r in a)/len(a),'improved':sum(r['methods'][m]['score']<r['base'] for r in a),'wall':sum(r['methods'][m]['wall'] for r in a)}
s['train']={'N':len(d['train']),'improvements':sum(r[-1]<r[-2] for r in d['train'])}
(P/'summary.json').write_text(json.dumps(s,indent=2));print(json.dumps(s,indent=2))
