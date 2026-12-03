"""Replay every chosen rewrite independently on all 16 Boolean inputs."""
import collections
import gzip
import itertools
import json
import statistics
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parents[1]/'alchemy_compression'
roots=json.loads((SOURCE/'seed42.dataset.json').read_text())['test']
gates=list(itertools.permutations(range(4),2))
def check(w):
    xs=list(range(16))
    for g in w:
        s,d=gates[g]
        xs=[x^(((x>>s)&1)<<d) for x in xs]
    return xs

def main():
    costs=collections.defaultdict(dict)
    truth={}
    n=0
    from contextlib import ExitStack
    with ExitStack() as stack:
        f=itertools.chain.from_iterable(stack.enter_context(gzip.open(HERE/name,'rt')) for name in ('tie.jsonl.gz','classical_tie.jsonl.gz'))
        for line in f:
            r=json.loads(line)
            index=r['id'],r['rep']
            w=roots[index[0]].copy()
            for pos,old,new in r['edits']:
                before=tuple(w[pos:pos+old])
                after=tuple(new)
                for part in (before,after):
                    if part not in truth:
                        truth[part]=check(part)
                assert truth[before]==truth[after]
                w[pos:pos+old]=new
            assert w==r['end'] and check(w)==check(roots[index[0]])
            costs[r['arm']][index]=len(w)
            n+=1
    out={}
    for name,v in costs.items():
        byroot=[statistics.mean(v[j,k]-costs['full'][j,k] for k in range(8)) for j in range(128)]
        out[name]=dict(mean=statistics.mean(v.values()),roots_full_better=sum(x>0 for x in byroot),
                       roots_same=byroot.count(0),roots_full_worse=sum(x<0 for x in byroot))
    witness=max(costs['full'],key=lambda i:min(costs[a][i] for a in ['length','edit','shuffle','uniform'])-costs['full'][i])
    print(json.dumps(dict(n=n,arms=out,case=witness,case_costs={a:v[witness] for a,v in costs.items()}),indent=2))
if __name__=='__main__':
    main()
