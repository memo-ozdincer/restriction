import itertools
import json
from pathlib import Path

report=json.loads(Path("result.json").read_text())
rows=report["lineages"]
ids=report["private_ids"]
ll=[row["dictionary_loglik"] for row in rows]
center=[sum(col)/len(rows) for col in zip(*ll)]
centered=[[v-m for v,m in zip(row,center)] for row in ll]
def rank(row,idx):
    return 1+sum(x>row[idx]+1e-10 for x in row)
actual=sum(row[idx] for row,idx in zip(ll,ids))
permuted=[sum(row[idx] for row,idx in zip(ll,p)) for p in itertools.permutations(ids)]
out={"raw_ranks":[rank(row,i) for row,i in zip(ll,ids)],
     "centered_ranks":[rank(row,i) for row,i in zip(centered,ids)],
     "centered_choices":[max(range(24),key=row.__getitem__) for row in centered],
     "true":ids,"global_rank":1+sum(v>actual+1e-10 for v in permuted),
     "permutation_tail_ge":sum(v>=actual-1e-10 for v in permuted)/len(permuted)}
print(json.dumps(out,indent=2))
