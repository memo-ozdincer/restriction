import json
from pathlib import Path
rows=[json.loads(l) for l in Path("forks.jsonl").read_text().splitlines()]
assert [r["fork"] for r in rows]==[8,16,24,32]
arms=["carry","matched"]
totals={a:0 for a in arms}
selected=[]
details=[]
oracle=0
for row in rows:
    branches=row["branches"]
    for bank in range(2):
        for arm in [*arms,"fresh"]:
            examples=json.loads(Path(f"eval-{row['fork']}-{arm}-{bank}.json").read_text())
            assert len(examples)==len(set(x["id"] for x in examples))==128
            assert sum(e['correct'] for e in examples)/128==branches[arm][1][bank]
    choice=max(arms,key=lambda a:branches[a][1][0])
    eligible=branches["matched"][0]["fresh_norm"]>0
    delta=branches[choice][1][1]-branches[arms[1-arms.index(choice)]][1][1]
    selected.append(branches[choice][1][1])
    details.append(dict(step=row["fork"],choice=choice,delta=delta,eligible=eligible))
    oracle+=max(branches[a][1][1] for a in arms)/4
    for a in arms: totals[a]+=branches[a][1][1]/4
best=max(totals.values())
gain=sum(selected)/4-best
passed=gain>=.03 and set(arms)=={r['choice'] for r in details if r['eligible'] and r['delta']>=.03}
summary=dict(passed=passed,details=details,fixed=totals,confirmed_gain=gain,hindsight_upper_gain=oracle-best)
Path("summary.json").write_text(json.dumps(summary,indent=2))
print(summary)
