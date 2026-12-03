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
name=sys.argv[1] if len(sys.argv)>1 else 'adder_n10'
r=next(x for x in rows if x['name']==name)
cert=next(x for x in json.loads((here/'certificates.json').read_text())['rows'] if x['name']==r['name'])
gates=r['interactions']
patterns=cert['active']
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
for mode in (1,0,2,3):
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
    results.append(dict(mode=mode,lower=int(lo),best=int(best),exact=bool(int(exact)),
                        expanded=int(expanded),stored=int(stored),seconds=float(seconds),path=path))
    (here/('astar-'+name+'.json')).write_text(json.dumps(results,indent=1)+'\n')
    print(hdr,flush=True)
