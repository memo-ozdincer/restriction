import json,statistics,gzip,collections
from pathlib import Path
p=Path(__file__).parent
r=json.loads((p/'result.json').read_text() if (p/'result.json').exists() else gzip.decompress((p/'result.json.gz').read_bytes()));rows=r['rows'];res=r['results'];assert sum(len(b['original'][0]['valid']) for b in res)==len(rows)
allq=[(b,i) for b in res for i in range(len(b['cold'][0]['valid']))]
q=[(b,i) for b,i in allq if b['original'][15]['valid'][i] and all(z['valid'][i] for z in b['original'][15:32]) and b['cold'][-1]['valid'][i]]
print('instances',len(rows),'qualified',len(q),'solution-change med/min/max',statistics.median(x['n_solution_edits'] for x in rows),min(x['n_solution_edits'] for x in rows),max(x['n_solution_edits'] for x in rows))
print('native old',sum(b['original'][15]['valid'][i] for b,i in allq),'cold edited',sum(b['cold'][-1]['valid'][i] for b,i in allq))
def firstpersistent(flags):
 return max((j+1 for j,x in enumerate(flags) if not x),default=0)+1 if flags[-1] else len(flags)+1
def get(b,mode):return b['cold'] if mode=='cold' else b['arms'][f'16_{mode}']
def summarize(mode,qual):
 traces=[[s['valid'][i] for s in get(b,mode)] for b,i in qual]
 return {'final':sum(t[-1] for t in traces),'at_each_tick':[sum(t[j] for t in traces) for j in range(16)],'median_persistent':statistics.median(firstpersistent(t) for t in traces),'any_correct':sum(any(t) for t in traces),'qualified':len(qual),'Q_accept_wrong':sum(get(b,mode)[-1]['q'][i]>=0 and not get(b,mode)[-1]['valid'][i] for b,i in qual)}
modes=['cold']+[x.removeprefix('16_') for x in res[0]['arms']]
summary={'ids':[rows[b['offset']+i]['public_index'] for b,i in q],'qualified':len(q),'all':len(rows),'native_original':sum(b['original'][15]['valid'][i] for b,i in allq),'native_edited':sum(b['cold'][-1]['valid'][i] for b,i in allq),'qualified_methods':{},'all_methods':{},'gar3':{}}
for mode in modes:
 s=summarize(mode,q);full=summarize(mode,allq);summary['qualified_methods'][mode]=s;summary['all_methods'][mode]=full
 print(mode,'qualified final',s['final'],'all final',full['final'],'ever',s['any_correct'],'median',s['median_persistent'],'wrong q',s['Q_accept_wrong'])
for prefix in ['gar_warm_','gar_cold_','gar_dynamic_']:
 modes=[prefix+str(s) for s in (604521,604522,604523)]
 union=sum(any(get(b,m)[-1]['valid'][i] for m in modes) for b,i in q)
 qbest=sum(max((get(b,m)[-1] for m in modes),key=lambda s:s['q'][i])['valid'][i] for b,i in q)
 summary['gar3'][prefix]={'qualified_final_union':union,'qualified_highest_Q':qbest,'cost':'3x16 steps, not matched to one arm'}
 print(prefix,'3draw union',union,'highest Q',qbest)
warmstale=sum(all(s['grid'][i]==b['original'][15]['grid'][i] for s in get(b,'warm')) for b,i in q)
summary['warm_all_ticks_identical_original']=warmstale
print('warm stale all ticks',warmstale,'work',r['work'],'elapsed',r['elapsed'])
(p/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
