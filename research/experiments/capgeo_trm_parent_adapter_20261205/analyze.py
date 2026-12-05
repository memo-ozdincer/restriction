import json,gzip,statistics
from pathlib import Path
from data import valid
p=Path(__file__).parent;r=json.loads((p/'result.json').read_text() if (p/'result.json').exists() else gzip.decompress((p/'result.json.gz').read_bytes()))
budgets=[2,4,6,8,12,16,24,32,40]
def process(dataset,rows):
 d=r[dataset];parents=d['parents'];child=[x for a in rows for x in (a['original'],a['edited'])];assert len(parents)*2==len(child)
 free=[valid(parents[i//2],x,9,3,3) for i,x in enumerate(child)]
 ans={};raw={}
 for kind in ('true','decoded','cold','shuffled_z','shuffled_both','native_cold'):
  if kind not in d:continue
  traces=[None]*len(child)
  for block in d[kind]:
   for j in range(len(block['ticks'][0]['valid'])):traces[block['offset']+j]=[x['valid'][j] for x in block['ticks']]
  assert all(x is not None for x in traces)
  first=[next((i+1 for i,y in enumerate(x) if y),17) for x in traces]
  # Parent decode hit common to all parent-aware methods, including cold.
  variants=[(kind+'_parent',2,True)]
  if kind in ('cold','native_cold'):variants.append((kind+'_independent',0,False))
  for label,age,auto in variants:
   hit=[0 if auto and f else t for f,t in zip(free,first)];cost=[]
   for i in range(len(rows)):
    a,b=hit[2*i:2*i+2];cost.append({'index':rows[i]['index'],'hits':[a,b],'cost':age+min(a,16)+min(b,16),'solved':max(a,b)<=16})
   good=[x['cost'] for x in cost if x['solved']]
   dct=dict(solve_all=len(good),median_work=statistics.median(good) if good else None,coverage={str(b):sum(x['solved'] and x['cost']<=b for x in cost) for b in budgets},unresolved=sum(x>0 for x in hit),unresolved_solved=sum(0<x<=16 for x in hit),raw_exact_at1=sum(x[0] for x in traces),raw_exact_at16=sum(x[-1] for x in traces))
   ans[label]=dct;raw[label]=cost;print(dataset,label,dct)
 return {'summary':ans,'families':raw}
summ={}
for name,fn in [('validation','validation_pairs.json'),('test','test_pairs.json')]:
 rows=json.loads((p/fn).read_text())['rows'];summ[name]=process(name,rows)
print('training',[(k,v[-1]) for k,v in r['training'].items()]);print('work',r['work_supervision_ticks'],'wall',r['wall'],'params',r['adapter_params'])
(p/'summary.json').write_text(json.dumps(summ,indent=2)+'\n')
