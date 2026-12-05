import gzip,json
from pathlib import Path
P=Path(__file__).parent;d=json.load(gzip.open(P/'results.json.gz','rt'));assert len(d['rows'])==32
a={}
for n in (16,32,64,128):
 r=[r for r in d['rows'] if r['n']==n];a[str(n)]={'n':len(r),'generator_total':sum(q['known_generator'] for q in r)}
 for m in ('greedy','random','learned','pmh'):
  a[str(n)][m]={'best_total':sum(q['arms'][m]['best'] for q in r),'seconds':sum(q['arms'][m]['seconds'] for q in r),'wins_vs_greedy':sum(q['arms'][m]['best']<q['arms']['greedy']['best'] for q in r),'ties_vs_greedy':sum(q['arms'][m]['best']==q['arms']['greedy']['best'] for q in r)}
  for q in r:
   assert len(q['arms'][m]['rows'])==8
   for c in q['arms'][m]['rows']:
    x=q['x'];rows=[sum(int(v)<<j for j,v in enumerate(s)) for s in x]
    for z in c['seq']:u,v=divmod(z,n);assert u!=v;rows[v]^=rows[u]
    assert rows==[1<<i for i in range(n)] and c['score']==len(c['seq'])
a['training']={'seconds':d['train_seconds'],'base_score':d['train'][0]['score'],'best_score':min(z['score'] for z in d['train']),'finishes':len(d['train'])*16}
(P/'summary.json').write_text(json.dumps(a,indent=2));print(json.dumps(a,indent=2))
