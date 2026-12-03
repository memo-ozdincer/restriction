from pathlib import Path
import gzip,json,collections
P=Path(__file__).resolve().parent
d=json.load(gzip.open(P/'root_records.json.gz'));r={c:{x['root']:x for x in a} for c,a in d.items()}
out={}
for th in (0,1,8,16,32,64):
 k=[x for x in r['c1'] if r['c1'][x]['duplicate_failed']>=th]
 u=[x for x in k if r['c1'][x]['first'] is None]
 out[str(th)]=dict(n=len(k),c1_unsolved=len(u),all={c:sum(r[c][x]['first'] is not None for x in k) for c in r},c1_unsolved_other_solved={c:sum(r[c][x]['first'] is not None for x in u) for c in r if c!='c1'})
lost=[x for x in r['c1'] if r['c1'][x]['first'] is None and r['c0'][x]['first'] is not None]
gained=[x for x in r['c1'] if r['c1'][x]['first'] is not None and r['c0'][x]['first'] is None]
out['lost_gained']=dict(lost=len(lost),gained=len(gained),lost_dup_c1=sum(r['c1'][x]['duplicate_failed'] for x in lost),gained_dup_c1=sum(r['c1'][x]['duplicate_failed'] for x in gained),lost_top=sorted([dict(root=x,c1_duplicate=r['c1'][x]['duplicate_failed'],c0_first=r['c0'][x]['first'],c2_first=r['c2'][x]['first'],c3_first=r['c3'][x]['first']) for x in lost],key=lambda x:x['c1_duplicate'],reverse=True))
if lost:
 t=out['lost_gained']['lost_top'][0]['root'];I=P.parents[3]/'artifacts/failed-proof-corpora/internal-recovery'
 raws={}
 for p in I.rglob('eval128-*/artifacts/proofs/*.jsonl'):
  c=p.parents[2].name.split('-')[1];q=[]
  with p.open() as f:
   for l in f:
    x=json.loads(l)
    if x['theorem_name']==t:q.append(x)
  q=sorted(q[:128],key=lambda x:x['candidate_index'])
  z=next((x for x in q if x['correct']),None);cc=collections.Counter(x['proof'] for x in q if x['failure_class']=='lean_rejected' and not x['timed_out'] and x['verifier_error'] is None)
  raw=dict(first_correct=dict(index=z['candidate_index'],proof=z['proof'],proposal_id=z['proposal_id']) if z else None,most_rejected=dict(proof=cc.most_common(1)[0][0],count=cc.most_common(1)[0][1]) if cc else None)
  raws[c]=raw
 out['witness']=dict(root=t,raw=raws)
(P/'cross.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print({k:v for k,v in out.items() if k not in ('witness','lost_gained')});print(out['lost_gained']['lost_top'][:5])
