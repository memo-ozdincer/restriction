from pathlib import Path
import json
from collections import Counter

rows=list(map(json.loads,Path('inverse-shards.jsonl').read_text().splitlines()))
assert len(rows)==384
for budget in (7,8):
    group=[r for r in rows if r['budget']==budget]
    assert len(group)==192 and {r['shard'] for r in group}==set(range(192))
    assert all(r['status']=='UNSAT' and r['total']==497 for r in group)
    assert sum(r['assigned'] for r in group)==497
    if budget==7: assert sum(r['nodes']-1 for r in group)==497
    print(json.dumps(dict(budget=budget,branches=497,shards=192,
                          status_counts=Counter(r['status'] for r in group),
                          nodes=sum(r['nodes'] for r in group))))
