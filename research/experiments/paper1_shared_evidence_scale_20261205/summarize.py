import gzip,json,collections
from pathlib import Path
P=Path(__file__).parent;d=json.load(gzip.open(P/'results.json.gz','rt'));assert len(d)==100
assert len({r['name'] for r in d})==100
out={}
for r in d:
 for k,modes in r['res'].items():
  winners=sorted((v,j) for j,v in enumerate(r['scores']))[:int(k)]
  for m,q in modes.items():
   seen=set(q['trace']);complete=[];pending=[]
   for j,req in enumerate(r['req']):
    req={int(a):v for a,v in req.items()};lb=r['lower'][j]+sum(r['deltas'][a]*v for a,v in req.items() if a in seen)
    if set(req)<=seen:assert lb==r['scores'][j];complete.append((lb,j))
    else:pending.append((lb,j))
   assert sorted(complete)[:int(k)]==winners and all(z>=winners[-1] for z in pending)
   if m.startswith('oracle'):assert q['status']==0
for w in (16,32,64,128,256):
 a=[r for r in d if r['width']==w];o={'raw_chunks':sum(r['raw_chunks'] for r in a),'unique_chunks':sum(r['exhaustive']['chunks'] for r in a),'exhaustive_proxy':sum(r['exhaustive']['proxy'] for r in a)}
 for k in ('1','8'):
  o[k]={}
  for m in ('outer','residual','shared','oracle_time','oracle_count'):
   o[k][m]={v:sum(q['res'][k][m][v] for q in a) for v in ('proxy','chunks','actions','residuals')}
 out[str(w)]=o
(P/'summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
