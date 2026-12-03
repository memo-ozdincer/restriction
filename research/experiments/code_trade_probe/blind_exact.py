"""Probability under each possible seventh action followed by uniform max-degree ties."""
import json
from fractions import Fraction
from pathlib import Path
from survival import completions, probability
from release import ALL, COMPAT, WORDS

root=Path(__file__).resolve().parent
prefix=json.loads((root/'one.json').read_text())['words'][:6]
targets=completions(prefix)
active=ALL
for x in prefix: active &= COMPAT[x]
rows=[]
for x in WORDS:
    if not active>>x&1: continue
    options=[t for t in targets if x in t]
    scores=probability(prefix+[x],options)
    p=sum((Fraction(r['p']) for r in scores),Fraction())
    rows.append(dict(move=x,degree=(active&COMPAT[x]).bit_count(),optimal_completions=len(options),p=str(p)))
(root/'blind_exact.json').write_text(json.dumps(dict(targets=len(targets),rows=rows),indent=2)+'\n')
print(len(targets),len(rows),sum((Fraction(r['p']) for r in rows),Fraction())/len(rows))
