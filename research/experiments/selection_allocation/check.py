"""Check individual allocation costs directly and average cutoff ties analytically."""
import json
from pathlib import Path

here=Path(__file__).parent
cal=json.loads((here/'calibration.json').read_text())
test=json.loads((here/'results.json').read_text())
rule=cal['rule']; idx=['raw_winner_regret','median_relative_saving','relative_spread','consensus'].index(rule)
result={}
for name,row in [('gold',cal['gold']),*test['panels'].items()]:
    before=row['after_four'];six=row['after_six'];end=row['after_eight'];n=len(before)
    cases=row['arms'][rule]['selected'];assert len(set(cases))==n//2
    observed=sum(b if j not in cases else e for j,(b,e) in enumerate(zip(before,end)))/n
    assert abs(observed-row['arms'][rule]['mean'])<1e-8
    assert all(b>=s-1e-7 and s>=e-1e-7 for b,s,e in zip(before,six,end))
    assert sum(b>e+1e-6 for b,e in zip(before,end))<=n//2
    assert abs(row['arms']['oracle']['mean']-sum(end)/n)<1e-7
    priority=[x[idx] for x in row['scores']];cut=sorted(priority,reverse=True)[n//2-1]
    above=[j for j,p in enumerate(priority) if p>cut];at=[j for j,p in enumerate(priority) if p==cut]
    probability=(n//2-len(above))/len(at)
    avg=sum((e if j in above else ((1-probability)*b+probability*e if j in at else b))
            for j,(e,b) in enumerate(zip(end,before)))/n
    result[name]={'fixed_tie':observed,'all_tie_breaks_expected':avg,'cutoff_tie_size':len(at)}
print(result)
(here/'checks.json').write_text(json.dumps(result,indent=1)+'\n')
