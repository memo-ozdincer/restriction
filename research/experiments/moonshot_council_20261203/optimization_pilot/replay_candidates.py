from pathlib import Path
import json
P=Path(__file__).resolve().parent;E=P/'evidence'
net=json.load(open(E/'record.json'))['network']
def sort_scalar(n,network,x):
 # independent tuple implementation, no packed-mask actions
 a=[(x>>j)&1 for j in range(n)]
 for l in network:
  used=set()
  for i,j in l:
   assert 0<=i<j<n and i not in used and j not in used;used|={i,j};a[i],a[j]=min(a[i],a[j]),max(a[i],a[j])
 return sum(v<<j for j,v in enumerate(a))
def expect(n,x):return sum(1<<j for j in range(n-x.bit_count(),n))
rows=[]
def check_panel(d,k):
 w=d['window'];n=d['n'];prefix=net[:w];suffix=[] if k.startswith('suffix') else net[w+3:];base=d.get('initial',[]);history=set(base)
 if k.startswith('continue'):
  prev=json.load(open(E/f'window{w:02d}'/'result.json'));history.update(prev['initial'])
  for r in prev['rows']:history.update(r.get('counterexamples',[]))
 for i,r in enumerate(d['rows']):
  if 'candidate' not in r:continue
  c=prefix+r['candidate']+suffix
  for x in history:assert sort_scalar(n,c,x)==expect(n,x),(k,i,x)
  for x in r['counterexamples']:assert sort_scalar(n,c,x)!=expect(n,x),(k,i,x)
  raw=r['counterexamples'][0] if r['counterexamples'] else None
  record=dict(panel=k,attempt=i,verified_prior_rows=len(history),verified_counterexamples=len(r['counterexamples']))
  if raw is not None:
   record.update(input=raw,prefix_image=sort_scalar(n,prefix,raw),candidate_output=sort_scalar(n,c,raw),correct_output=expect(n,raw))
   assert sort_scalar(n,net,raw)==expect(n,raw)
  history.update(r['counterexamples']);rows.append(record)
for f in sorted(E.glob('*/result.json')):
 if f.parent.name=='smoke':continue
 check_panel(json.load(open(f)),f.parent.name)
out=dict(candidates=len(rows),prior_row_checks=sum(x['verified_prior_rows'] for x in rows),counterexample_checks=sum(x['verified_counterexamples'] for x in rows),rows=rows)
(P/'candidate_replay.json').write_text(json.dumps(out,indent=2));print({k:v for k,v in out.items() if k!='rows'});print([r for r in rows if r['panel'].startswith('suffix')])
