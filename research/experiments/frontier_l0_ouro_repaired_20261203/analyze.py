"""Offline summary only; never imports or queries the model."""
import json,collections,statistics,sys
from pathlib import Path

def count(rows,key):
    x=[v for r in rows for v in r[key]]
    return {'n':len(x),'exact':sum(v['exact'] for v in x),'first_exact':sum(v['first_exact'] for v in x),'semantic':sum(v['semantic'] for v in x),'tokens':dict(collections.Counter(v['steps'][0]['text'] for v in x)),'answers':dict(collections.Counter(v['text'] for v in x)),'mean_first_gold_probability':statistics.mean(v['steps'][0]['gold_p'] for v in x),'dual_suffix_exact':sum(all(x['exact'] for x in r[key][i:i+2]) for r in rows for i in [0,2,4])}
def wrong(rows,kind):
    elig=[];resc=[]
    for r in rows:
      for j in [0,2,4]:
        if not all(x['exact'] for x in r['native'][j:j+2]):continue
        if kind=='fixed_age':
            pred=r['marker_preds'][1][j:j+2]; ok=all(x['semantic'] and not x['exact'] for x in pred)
        else:
            pred=r['prefix'][j:j+2];ok=all(x['semantic'] and not x['exact'] and len(x['tokens'])==1 for x in pred)
        if not ok:continue
        elig.append(r)
        if 'soft_norm' in r.get('arms',{}) and all(x['exact'] for x in r['arms']['soft_norm'][j:j+2]) and not any(x['exact'] for x in r['arms']['hard_norm'][j:j+2]):resc.append(r)
    return {'eligible_histories':len(elig),'eligible_families':len(set(id(r) for r in elig)),'joint_rescue_histories':len(resc),'joint_rescue_families':len(set(id(r) for r in resc))}
p=Path(sys.argv[1] if len(sys.argv)>1 else 'result.json');x=json.loads(p.read_text());out={k:x.get(k) for k in ['qualified_target','causal_qualified','work','parity','elapsed','peak_gpu','gpu']};out['panels']={}
for name,panels in x['panels'].items():
 out['panels'][name]=[]
 for t in panels:
  rows=t['rows'];q={k:v for k,v in t.items() if k!='rows'};q['native_counts']=count(rows,'native')
  if 'prefix' in rows[0]:
    q['prefix_counts']=count(rows,'prefix');q['marker_pred']=[{'semantic':sum(a['semantic'] for r in rows for a in r['marker_preds'][age]),'exact':sum(a['exact'] for r in rows for a in r['marker_preds'][age]),'text':dict(collections.Counter(a['text'] for r in rows for a in r['marker_preds'][age]))} for age in range(4)]
    q['wrong_fixed_age']=wrong(rows,'fixed_age');q['wrong_native_same_slot_digit']=wrong(rows,'actual_native')
  out['panels'][name].append(q)
Path('summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
