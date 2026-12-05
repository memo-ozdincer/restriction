"""Test classification conjecture at width six, skipping analytically proved graphs."""
import json,itertools as it
from run import graphs
from extend import closure
def multipartite(n,edges):
    E={tuple(sorted(e)) for e in edges}
    return all(tuple(sorted((a,b))) in E or tuple(sorted((b,c))) in E or tuple(sorted((a,c))) not in E for a,b,c in it.permutations(range(n),3))
for edges in graphs(6):
    if multipartite(6,edges):
        r=dict(n=6,edges=edges,status='theorem')
    else:r=closure(6,edges,10000)
    print(json.dumps(r),flush=True)
