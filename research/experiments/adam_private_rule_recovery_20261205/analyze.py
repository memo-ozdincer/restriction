"""Verify the prospectively chosen checkpoints, evaluate all gates, export plain summary."""
import itertools
import json
import statistics
from pathlib import Path

r=json.loads(Path("result.json").read_text())
rows=r["lineages"]
N=len(rows)
MIX=("AB","BA","BAB")
def ex(arm,d,k):
    return arm["depths"][str(d)][k]["exact"]
def mean(xs):
    return statistics.mean(xs)
def ea(arm,k):
    return mean(ex(arm,d,k) for d in [6,9])
def score_id(matrix,ident):
    return mean(matrix[ident][j]-matrix[j][ident] for j in range(N) if j!=ident)
all_lineages=[]
for index,line in enumerate(rows):
    a=line["arms"]
    old=line["old_gate"]
    valid=[int(t) for t,m in line["checkpoints"].items() if
           line["joint_ok"] and old["A"]["exact"]>=.9 and old["B"]["exact"]<=.5
           and m["B"]["exact"]>=.9 and old["A"]["exact"]-m["A"]["exact"]>=.3]
    assert (min(valid) if valid else None)==line.get("selected_B_step")
    summary={"own_id":line["code"],"joint":line["joint_ok"],"step":line.get("selected_B_step"),
             "op":{k:[ea(arm,s) for s in ("A","B","AB","BA","BAB")] for k,arm in a.items()}}
    if valid:
        decisions={}
        for d in (6,9):
            lost=ex(a["early"],d,"A")-ex(a["late"],d,"A")
            if lost<=0:
                raise ValueError("A loss did not transfer to this untouched panel")
            recovered=(ex(a["blind"],d,"A")-ex(a["late"],d,"A"))/lost
            bdelta=ex(a["blind"],d,"B")-ex(a["late"],d,"B")
            mixed=[ex(a["blind"],d,k)-max(ex(a[base],d,k) for base in ("late","entropy"))
                   for k in MIX]
            decisions[d]=dict(fraction_recovered=recovered,b_delta=bdelta,mixed_gain=mixed,
                pass_native=bool(recovered>=.5 and bdelta>=-.02 and min(mixed)>=.1))
        summary["decision"]=decisions
        summary["dictionary_id"]=line["dictionary_id"]
        summary["history_scores"]={k:[score_id(arm["own_vs_decoy"],h) for h in range(N)]
                                   for k,arm in a.items()}
    all_lineages.append(summary)
qual=[i for i,row in enumerate(rows) if row["qualified"]]
out=dict(lineages=all_lineages,qualified=len(qual),total=N)
if len(qual)==N:
    out["attribution"]={}
    for arm in all_lineages[0]["history_scores"]:
        scores=[row["history_scores"][arm] for row in all_lineages]
        actual=mean(scores[i][i] for i in range(N))
        perms=[mean(scores[i][a] for i,a in enumerate(perm)) for perm in itertools.permutations(range(N))]
        out["attribution"][arm]=dict(score=actual,rank_strictly_greater=1+sum(v>actual+1e-12 for v in perms),
             tail_ge=sum(v>=actual-1e-12 for v in perms)/len(perms),
             unique_own_best=sum(scores[i][i]>max(v for j,v in enumerate(scores[i]) if j!=i)
                                 for i in range(N)))
out["never"]={step:{mode:[{k:ea(record,k) for k in ("A","B","AB","BA","BAB")} for record in records]
                         for mode,records in arms.items()} for step,arms in r["never_A"].items()}
out["counts"]=r["counts"]
Path("summary.json").write_text(json.dumps(out,indent=2)+"\n")
print("qualified",len(qual),"/",N)
for i,line in enumerate(all_lineages):
    print("line",i,"code",line["own_id"],"step",line["step"],"dict",line.get("dictionary_id"))
    for k,x in line["op"].items():
        print("  ",k," ".join(f"{p:.3f}" for p in x))
print(out.get("attribution",{}))
