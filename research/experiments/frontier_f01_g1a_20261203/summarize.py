"""Read immutable per-root logs; do not select any checkpoint, root or depth."""
import json,sys,gzip
from pathlib import Path
from statistics import mean
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
def counts(r):
 short=[a[-1]==b for a,b,h in zip(r['preds'],r['targets'],r['hops']) if h<=8]
 long=[a[-1]==b for a,b,h in zip(r['preds'],r['targets'],r['hops']) if h>=13]
 return dict(short=(sum(short),len(short)),long=(sum(long),len(long)))
def acc(r):
 return {k:100*a/b for k,(a,b) in counts(r).items()}
def long_transitions(a,b):
 pre=[u[-1]==t for u,t,h in zip(a['preds'],a['targets'],a['hops']) if h>=13]
 post=[u[-1]==t for u,t,h in zip(b['preds'],b['targets'],b['hops']) if h>=13]
 return dict(loss=sum(x and not y for x,y in zip(pre,post)),gain=sum(y and not x for x,y in zip(pre,post)))
def criteria(s,l):
 return l>=10.-1e-9 and s<=4.+1e-9 and l>=5*max(s,0)-1e-9
out={};qualified=[];passing=[];expected=1+4*3+2+4+2*3*4
for pre in (0,16,32,48):
 f=p/f'pre{pre}.jsonl'
 if f.exists(): data=f.read_text()
 elif f.with_suffix('.jsonl.gz').exists(): data=gzip.open(f.with_suffix('.jsonl.gz'),'rt').read()
 else:continue
 rows=[json.loads(l) for l in data.splitlines() if l.strip()]
 if not rows:continue
 assert len({(r['arm'],r['horizon']) for r in rows})==len(rows)
 ref=rows[0]
 assert ref['arm']=='frozen'
 assert all(r['ids']==ref['ids'] and r['targets']==ref['targets'] and r['hops']==ref['hops'] for r in rows)
 base=acc(ref);qual=base['short']>=50 and base['long']>=10
 if qual:qualified.append(pre)
 arms={}
 for r in rows:
  a=acc(r);d={k:base[k]-v for k,v in a.items()};arms[(r['arm'],r['horizon'])]=dict(arm=r['arm'],horizon=r['horizon'],counts=counts(r),acc=a,drop=d,qual_criteria=criteria(d['short'],d['long']),transitions=long_transitions(ref,r),relative_l2=r['relative_l2'])
 gates={};pp=False
 for h in (5,20):
  required=[(a,h) for a in ('actual','opposite','momentum','decay')]+[(f'{fam}_{j}',h) for fam in ('global','tensor','preconditioner') for j in range(4)]
  if not all(k in arms for k in required):continue
  a=arms[('actual',h)];m=arms[('momentum',h)];o=arms[('opposite',h)];w=arms[('decay',h)]
  mx=max(arms[k]['drop']['long'] for k in required[4:])
  passes=qual and a['qual_criteria'] and m['qual_criteria'] and a['drop']['long']>mx+1e-9
  pp|=passes
  gates[h]=dict(pass_gate=passes,max_control_long_drop=mx,actual=a,momentum=m,decay=w,opposite=o)
 if pp:passing.append(pre)
 out[pre]=dict(complete=len(rows)==expected,rows=len(rows),eligible=qual,baseline=base,gates=gates,arms=list(arms.values()),elapsed=rows[-1]['seconds'])
result=dict(expected_rows_per_checkpoint=expected,complete=all(x['complete'] for x in out.values()) and len(out)==4,qualified=qualified,passing=passing,pre=out)
result['status']='PASS' if result['complete'] and len(passing)>=2 else 'FAIL' if result['complete'] and len(qualified)>=2 else 'BLOCKED' if result['complete'] else 'PENDING'
print(json.dumps(result,indent=2))
