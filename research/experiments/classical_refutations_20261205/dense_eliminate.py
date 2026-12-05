"""Worst-case first-pair elimination, checked against small exact cases."""
import gzip
import json
from functools import cache
from itertools import combinations
from pathlib import Path
from minors import normalize,transpose
from xor import search,bounds


@cache
def lower(rows):
    n=max(rows,default=0).bit_length()
    if n<=5:
        inputs=frozenset(1<<i for i in range(n))
        targets=frozenset(rows)
        extra=0
        while not search(inputs,targets,extra)[0]: extra+=1
        return len(rows)+extra
    columns=transpose(rows,n)
    deletions=[normalize(r & ~(1<<i) for r in rows) for i in range(n)]
    children=[lower(c) for c in deletions]
    independent=max(v+max(1,len(rows)-len(c)) for c,v in zip(deletions,children))
    # A first gate combines two inputs. If their columns differ, at least
    # one is also used in another gate. Zeroing that input removes both.
    pair_bound=min(min(children[i],children[j])+1+int(columns[i]!=columns[j])
                   for i,j in combinations(range(n),2))
    return max(independent,pair_bound,bounds(rows))


if __name__=='__main__':
    for r in map(json.loads,Path('frontier-deep.jsonl').read_text().splitlines()):
        if r['extra']==4:
            rows=normalize(r['rows'])
            print(r['seed'],r['transposed'],lower(rows))
