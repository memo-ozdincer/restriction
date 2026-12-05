from fractions import Fraction as Q
import json
from pathlib import Path
P=Path(__file__).parent
res=[]
for i in range(16):
 p=json.load(open(P/f'proof-{i}.json'))
 r=json.load(open(P/f'replay-proof-{i}.json'))
 if 'K' not in r:res.append({'i':i,'uncertified':r['uncertified']});continue
 gap=max(abs(Q(a)-Q(b)) for row,rr in zip(*p['centers']) for a,b in zip(row,rr))
 sep=gap-2*Q(p['R'])
 res.append({'i':i,'word':p['word'],'entry_tick':r['entry_tick'],'K':r['K'],'epsilon':p['epsilon'],'radius':p['R'],'phase_center_gap_exact':str(gap),'consecutive_state_separation_lower':str(max(Q(0),sep)),'consecutive_state_separation_lower_decimal':float(max(Q(0),sep)),'provably_distinct_phases':sep>0})
(P/'phase_audit.json').write_text(json.dumps(res,indent=2))
print('exact replays',sum('K'in q for q in res),'distinct phases',sum(q.get('provably_distinct_phases',False) for q in res),'min separation',min(q['consecutive_state_separation_lower_decimal'] for q in res if q.get('provably_distinct_phases',False)))
