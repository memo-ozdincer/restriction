import json,gzip
from pathlib import Path
P=Path(__file__).resolve().parent
r=json.load(gzip.open(P/'archive.json.gz','rt'));live=json.load(open(P/'live.json'))
out={}
for n in (16,32,64,'all'):
 p=[q for q in r if n=='all' or q['width']==n]
 d=dict(roots=len(p),total_calls=sum(sum(q['calls']) for q in p),valid=sum(sum(x is not None for x in q['full_scores']) for q in p),unrestricted=sum(min(x for x in q['full_scores'] if x is not None) for q in p),unrestricted_compile_wall=sum(q['full_compile_seconds'] for q in p),known_outer_wall=sum(q['known_outer_seconds'] for q in p),arms={})
 for i,name in enumerate(['fixed_outer','optimized_outer']):
  a=[min(x for x in q['arms'][i]['scores'] if x is not None) for q in p];b=[min(x for x in q['full_scores'] if x is not None) for q in p]
  o=dict(best_gates=sum(a),mean_relative_diff=sum(x/y-1 for x,y in zip(a,b))/len(p),paired=[sum(x<y for x,y in zip(a,b)),sum(x==y for x,y in zip(a,b)),sum(x>y for x,y in zip(a,b))])
  for j,bb in enumerate((1,4)):
   o[str(bb)]=dict(calls=sum(q['arms'][i]['lazy'][j]['calls'] for q in p),layouts=sum(len(q['arms'][i]['lazy'][j]['touched']) for q in p),inner_compile_seconds=sum(sum(q['arms'][i]['times'][k] for k in q['arms'][i]['lazy'][j]['touched']) for q in p))
  d['arms'][name]=o
 out[str(n)]=d
out['live']={str(b):dict(logical=sum(a['logical'] for q in live for a in q['arms'] if a['batch']==b),unique=sum(a['unique'] for q in live for a in q['arms'] if a['batch']==b),layouts=sum(len(a['visited']) for q in live for a in q['arms'] if a['batch']==b),wall=sum(a['wall'] for q in live for a in q['arms'] if a['batch']==b),shared_prepare=sum(a['shared_prepare_seconds'] for q in live for a in q['arms'] if a['batch']==b)) for b in (50,4)}
if (P/'staged.json.gz').exists():
 staged=json.load(gzip.open(P/'staged.json.gz','rt'));out['staged']={}
 for n in (16,32,64,'all'):
  p=[q for q in staged if n=='all' or q['width']==n]
  if not p:continue
  out['staged'][str(n)]=dict(roots=len(p),gates=sum(q['overall'] for q in p),unrestricted=sum(q['unrestricted'] for q in p),outer_queries=sum(len(q['outer_query']) for q in p),outer_query_total=50*len(p),chunk_total=sum(sum(q['outer_chunks']) for q in p),chunks_used=sum(sum(q['outer_chunks'][i] for i in q['outer_query']) for q in p),calls=sum(sum(q['raw_calls'][i] for i in q['inner_query']) for q in p),call_total=sum(sum(q['raw_calls']) for q in p),outer_time_total=sum(sum(q['outer_time']) for q in p),outer_time_used=sum(sum(q['outer_time'][i] for i in q['outer_query']) for q in p),inner_time_used=sum(sum(q['inner_time'][i] for i in q['inner_query']) for q in p),prebound_seconds=sum(q['prebound_seconds'] for q in p))
(P/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
