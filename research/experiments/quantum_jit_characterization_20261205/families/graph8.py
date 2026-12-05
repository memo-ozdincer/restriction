import itertools as it
from pathlib import Path
import networkx as nx
graphs=nx.read_graph6('graph8c.g6')
assert len(graphs)==11117
for i,g in enumerate(graphs):
    assert len(g)==8 and nx.is_connected(g)
    mask=sum(1<<k for k,(a,b) in enumerate(it.combinations(range(8),2)) if g.has_edge(a,b))
    print(8,mask,f'mckay{i}')
