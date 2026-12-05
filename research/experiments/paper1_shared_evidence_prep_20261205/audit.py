import sys,gzip,json,collections,runpy
from pathlib import Path
P=Path(__file__).resolve().parent
r=runpy.run_path(str(P/'run.py'));live=r['live']
for f in sys.argv[1:]:
 rows=json.load(gzip.open(f,'rt'));count=0
 for d in rows:
  n=d['n'];x,_=live.gen(n,d['kind'],d['seed'])
  for a in d['arms'].values():
   assert a['digest']==d['arms']['numpy']['digest']
   assert (a['best'],a['id'],a['seq'])==tuple(d['arms']['numpy'][k] for k in ['best','id','seq'])
   z=[1<<j for j in range(n)]
   for gate in reversed(a['seq']):
    i,j=divmod(gate,n);assert i!=j and 0<=i<n and 0<=j<n;z[j]^=z[i]
   assert z==[sum(int(q)<<j for j,q in enumerate(row)) for row in x];count+=1
 print(str(f),len(rows),'roots',count,'independently reverse-replayed arms')
 for n in sorted({d['n'] for d in rows}):
  b=[d for d in rows if d['n']==n];stats=collections.Counter()
  for d in b:stats.update(d['arms']['shared']['stats'])
  print(n,'transition_hits',stats['transition_hit'],'transition_misses',stats['transition_miss'])
  for m in ['numpy','packed','shared']:
   print(m,{k:round(sum(d['arms'][m][k] for d in b),6) for k in ['prep','wall','query_time','verify_time']})
