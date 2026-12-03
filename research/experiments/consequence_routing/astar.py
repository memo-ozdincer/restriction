import gzip
import itertools
import json
import subprocess
import sys
import time
from pathlib import Path
import numpy as np
from run import layout_graph, replay

here=Path(__file__).parent
rows=json.load(gzip.open(here/'meeting.json.gz'))
config=sys.argv[2] if len(sys.argv)>2 else 'original'
name=sys.argv[1] if len(sys.argv)>1 else 'adder_n10'
r=next(x for x in rows if x['name']==name)
cert=next(x for x in json.loads((here/'certificates.json').read_text())['rows'] if x['name']==r['name'])
gates=r['interactions']
patterns=cert['active']
if config != 'original':
    assert config in ('single','greedy','integer')
    import itertools
    from certify import compile_table
    pairs,trans,finish=compile_table()
    costs=[]
    for subset in itertools.combinations(range(r['width']),4):
        state=offset=0
        for a,b in reversed(gates):
            if a in subset and b in subset:
                action=pairs.index(tuple(sorted((subset.index(a),subset.index(b)))))
                state,inc=trans[state,action]
                offset+=int(inc)
        costs.append((int(offset+finish[state]),subset))
    patterns=[]
    if config=='integer':
        from scipy.optimize import Bounds, LinearConstraint, milp
        cols=[(v,s) for v,s in costs if v]
        if cols:
            pairs_all=list(itertools.combinations(range(r['width']),2))
            incidence=np.array([[float(a in s and b in s) for _,s in cols] for a,b in pairs_all])
            fitted=milp(-np.array([v for v,_ in cols]),integrality=np.ones(len(cols)),
                        bounds=Bounds(0,1),constraints=LinearConstraint(incidence,0,1))
            assert fitted.success
            costs=[col for col,w in zip(cols,fitted.x) if w>.5]
            assert max((incidence @ (fitted.x>.5)),default=0)<=1
        else:
            costs=[]
    used=set()
    for cost,subset in sorted(costs,key=lambda item:(-item[0],item[1])):
        shared=set(itertools.combinations(subset,2))
        if cost and not (shared & used):
            patterns.append((subset,cost,1,1))
            used.update(shared)
            if config=='single':
                break
out=[(r['width'],len(gates),len(patterns),r['h4']['cost'],(patterns[0][3] if patterns else 1000000)),*gates]
pos,nxt=layout_graph(4)
rank={p:i for i,p in enumerate(itertools.permutations(range(4)))}
ordering=np.argsort([rank[tuple(q)] for q in pos])
for wires,cost,weight,den in patterns:
    val=np.zeros(24,dtype=int)
    rows=[val[ordering]]
    for a,b in reversed(gates):
        if a in wires and b in wires:
            dist=abs(pos[:,wires.index(a)]-pos[:,wires.index(b)])
            v=np.where(dist==1,val,10000)
            for _ in range(6):
                v=np.minimum(v,v[nxt].min(1)+1)
            val=v
        rows.append(val[ordering])
    assert rows[-1][0]==cost
    out.extend([(*wires,weight),*reversed(rows)])
text='\n'.join(' '.join(map(str,row)) for row in out)+'\n'
subprocess.run(['c++','-O3','-std=c++17',str(here/'astar.cpp'),'-o','/tmp/rrl-consequence-astar-'+name],check=True)
results=[]
for mode in ((1,0,2,3) if config=='original' else (1,)):
    log=subprocess.check_output(['/tmp/rrl-consequence-astar-'+name,str(mode),'1000000'],input=text,text=True)
    hdr,route=log.splitlines()
    lo,best,exact,expanded,stored,seconds=hdr.split()
    swaps=list(map(int,route.split()))
    path=[]
    if swaps:
        line=list(range(r['width']))
        i=0
        for s in [*swaps,None]:
            while i<len(gates) and abs(line.index(gates[i][0])-line.index(gates[i][1]))==1:
                path.append('gate')
                i+=1
            if s is not None:
                path.append(s)
                line[s],line[s+1]=line[s+1],line[s]
        assert replay(r['width'],gates,path)==int(best)
    elif int(best)==r['h4']['cost']:
        path=r['h4']['events']
    results.append(dict(mode=mode,root_packing_sum=sum(p[1]*p[2]/p[3] for p in patterns),lower=int(lo),best=int(best),exact=bool(int(exact)),
                        expanded=int(expanded),stored=int(stored),seconds=float(seconds),path=path))
    (here/('astar-'+name+('' if config=='original' else '-'+config)+'.json')).write_text(json.dumps(results,indent=1)+'\n')
    print(hdr,flush=True)
