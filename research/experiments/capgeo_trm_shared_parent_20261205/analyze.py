import json,gzip,statistics,collections
from pathlib import Path
p=Path(__file__).parent;r=json.loads((p/'result.json').read_text() if (p/'result.json').exists() else gzip.decompress((p/'result.json.gz').read_bytes()))
rows=r['rows'];blocks=r['results'];families=[]
for b in blocks:
 n=len(b['cold'][0]['valid'])//2
 for j in range(n):
  row=rows[b['offset']+j];families.append((b,j,row))
assert len(families)==len(rows)==87
budgets=[2,4,6,8,12,16,24,32,40]
def hit(trace,i):
 return next((t+1 for t,s in enumerate(trace) if s['valid'][i]),17)
def costs(method,age=0):
 out=[]
 for b,j,row in families:
  traces=b['cold'] if method in ('cold','decoded_cold') else b['cold_gar'] if method in ('cold_gar','decoded_gar') else b['arms'][f'{age}_{method}']
  hits=[0 if age and b[f'{age}_already_valid'][i] else hit(traces,i) for i in (2*j,2*j+1)]
  solved=all(h<=16 for h in hits)
  work=age+sum(min(h,16) for h in hits)
  out.append(dict(index=row['index'],public_index=row['public_index'],hits=hits,work=work,solved=solved))
 return out
all_methods={'cold':costs('cold'),'cold_gar':costs('cold_gar')}
for age in (2,8):
 for method in ['decoded_cold','decoded_gar','warm','new_given_reset','gar_warm','gar_dynamic','gar_dynamic_shuf_z','reset_y','reset_y_shuf_z','gain4']:
  all_methods[f'{age}_{method}']=costs(method,age)
summ={}
base={x['index']:x for x in all_methods['cold']}
for name,c in all_methods.items():
 good=[x for x in c if x['solved']];paired=[(x,base[x['index']]) for x in good if base[x['index']]['solved']]
 summ[name]=dict(solved_families=len(good),coverage={str(b):sum(x['solved'] and x['work']<=b for x in c) for b in budgets},median_work=statistics.median(x['work'] for x in good) if good else None,unresolved_children=sum(h>0 for x in c for h in x['hits']),unresolved_solved=sum(0<h<=16 for x in c for h in x['hits']),free_children=sum(h==0 for x in c for h in x['hits']),paired_median_work_ratio=statistics.median(a['work']/b['work'] for a,b in paired) if paired else None,pair_count=len(paired))
 print(name,summ[name])
print('actual experimental work',r['work'],'elapsed',r['elapsed'])
(p/'summary.json').write_text(json.dumps({'summary':summ,'families':all_methods},indent=2)+'\n')
