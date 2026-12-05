import json,statistics,sys,gzip
from pathlib import Path
p=Path(__file__).parent
r=json.loads((p/'result.json').read_text() if (p/'result.json').exists() else gzip.decompress((p/'result.json.gz').read_bytes()));rows=r['rows'];res=r['results'];assert sum(len(b['original'][0]['valid']) for b in res)==len(rows)
print('instances',len(rows),'median edited clues',statistics.median(x['n_clue_edits'] for x in rows),'minmax edits',min(x['n_clue_edits'] for x in rows),max(x['n_clue_edits'] for x in rows))
print('native',sum(sum(b['original'][15]['valid']) for b in res),'cold edited',sum(sum(b['cold'][-1]['valid']) for b in res))
allrows={}
for age in [8,16]:
 q=[(b,i) for b in res for i in range(len(b['cold'][0]['valid'])) if b['original'][age-1]['valid'][i] and all(z['valid'][i] for z in b['original'][age-1:age+16]) and b['cold'][-1]['valid'][i]]
 print('age',age,'qualified',len(q),'IDs',[rows[b['offset']+i]['public_index'] for b,i in q])
 def firstpersistent(flags):
  return max((j+1 for j,x in enumerate(flags) if not x),default=0)+1 if flags[-1] else len(flags)+1
 table={}
 for mode in ['cold','warm','reset_y','reset_z','overdrive2','overdrive4','opposite','old_recall','same_answer','same_answer_gain']:
  traces=[[s['valid'][i] for s in (b['cold'] if mode=='cold' else b['arms'][f'{age}_{mode}'])] for b,i in q]
  row={'final':sum(t[-1] for t in traces),'at_each_tick':[sum(t[j] for t in traces) for j in range(16)],'median_persistent':statistics.median(firstpersistent(t) for t in traces),'any_correct':sum(any(t) for t in traces),'qualified':len(q)}
  table[mode]=row;print(mode,row)
 allrows[str(age)]=table
(p/'summary.json').write_text(json.dumps(allrows,indent=2)+'\n')
