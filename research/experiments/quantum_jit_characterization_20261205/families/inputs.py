import networkx as nx, itertools as it, json
def line(g,name):
    g=nx.convert_node_labels_to_integers(g)
    n=len(g);E={tuple(sorted(e)) for e in g.edges()};mask=sum(1<<k for k,e in enumerate(it.combinations(range(n),2)) if e in E)
    print(n,mask,name)
for i,g in enumerate(nx.graph_atlas_g()):
    if len(g)==7 and nx.is_connected(g):line(g,f'atlas{i}')
for n in (6,7,8,9):
    for base in (nx.cycle_graph(5),nx.path_graph(4)):
        m=n-len(base)
        if m<1:continue
        for top in (nx.empty_graph(m),nx.complete_graph(m)):
            g=nx.full_join(base,top, rename=("a","b"));line(g,f'join{len(base)}_{n}_{top.number_of_edges()}')
    if n>=6:
        line(nx.cycle_graph(n),f'cycle{n}')
        # one duplicated vertex of C5, then universal vertices if more
        g=nx.cycle_graph(5);g.add_edges_from((5,i) for i in (1,4))
        if n>6:g=nx.full_join(g,nx.complete_graph(n-6),rename=("a","b"))
        line(g,f'blowupC5_{n}')
