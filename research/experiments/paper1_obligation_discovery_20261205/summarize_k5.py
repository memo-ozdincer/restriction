import json,pathlib,statistics,math
p=pathlib.Path(__file__).resolve().parent
roots={r['id']:r for r in json.loads((p/'roots.json').read_text())}
allrows=[];setups=[]
for n in (6,7):
 rows=[json.loads(x) for x in (p/f'search-k5-{n}.jsonl').read_text().splitlines()]
 setups += [v for v in rows if v.get('setup')]
 allrows += [v for v in rows if not v.get('setup')]
assert len(allrows)==4*96
seen=set()
for r in allrows:
 k=(r['root'],r['mode']);assert k not in seen;seen.add(k)
 x=roots[r['root']]['matrix'];n=r['n']
 for g in r['witness']:
   a,b=divmod(g,n);assert 0<=a<n and 0<=b<n and a!=b
   x^=((x>>(n*a))&((1<<n)-1))<<(n*b)
 assert x==sum(1<<(i*(n+1)) for i in range(n))
 assert r['upper']==len(r['witness']) and r['lower']<=r['upper'] and bool(r['certified'])==(r['lower']==r['upper'])
by={(r['root'],r['mode']):r for r in allrows}
for id in roots:
 if roots[id]['n']==8:continue
 group=[by[id,k] for k in range(4)]
 for a in group:
  for b in group:
   assert a['lower']<=b['upper']
   if a['certified'] and b['certified']:assert a['upper']==b['upper']
summs=[]
for n in (6,7):
 for panel in ('all','public','synthetic'):
  ids=[r['id'] for r in roots.values() if r['n']==n and (panel=='all' or ('synthetic' in r['id'])==(panel=='synthetic'))]
  for m in range(4):
   g=[by[id,m] for id in ids];paired=[(by[id,0],by[id,m]) for id in ids if by[id,0]['certified'] and by[id,m]['certified']]
   result=dict(n=n,panel=panel,mode=m,count=len(ids),cert=sum(bool(r['certified']) for r in g),mean_gap=statistics.mean(r['upper']-r['lower'] for r in g),nodes=sum(r['nodes'] for r in g),seconds=sum(r['seconds'] for r in g),median_seconds=statistics.median(r['seconds'] for r in g),same_cert=len(paired),node_gmean=math.exp(statistics.mean(math.log((a['nodes']+1)/(b['nodes']+1)) for a,b in paired)) if paired else None,time_gmean=math.exp(statistics.mean(math.log(max(a['seconds'],1e-9)/max(b['seconds'],1e-9)) for a,b in paired)) if paired else None,added=[id for id in ids if by[id,m]['certified'] and not by[id,0]['certified']],lost=[id for id in ids if by[id,0]['certified'] and not by[id,m]['certified']])
   summs.append(result)
 print('WIDTH',n)
 for m in summs:
  if m['n']==n and m['panel']=='all':print(m)
(p/'k5-summary.json').write_text(json.dumps(dict(setups=setups,summaries=summs,verified_paths=len(allrows)),indent=2)+'\n')
print('setups',setups,'verified all',len(allrows))
