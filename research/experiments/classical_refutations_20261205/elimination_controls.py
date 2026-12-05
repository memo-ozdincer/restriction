"""Compare deterministic deletion-only baselines to the saved certificate."""
from pathlib import Path
import json
from minors import normalize,lower


def baseline(rows,greedy):
    rows=normalize(rows)
    saved=0
    best=lower(rows)
    while rows:
        width=max(rows).bit_length()
        candidates=[]
        for i in range(width if greedy else 1):
            child=normalize(x & ~(1<<i) for x in rows)
            gain=max(1,len(rows)-len(child))
            candidates.append((gain+lower(child),-sum(v.bit_count() for v in child),-i,gain,child))
        _,_,_,gain,rows=max(candidates)
        saved+=gain
        best=max(best,saved+lower(rows))
    return best


if __name__=='__main__':
    aes=json.loads(Path('aes.jsonl').read_text())
    assert all(op=='D' for op,i in aes['path'])
    for name,rows in [('AES',aes['original'])]+[(f"seed{r['seed']}",r['rows']) for r in map(json.loads,Path('frontier-deep.jsonl').read_text().splitlines()) if r['extra']==4 and not r['transposed']]:
        print(name,baseline(rows,False),baseline(rows,True))
