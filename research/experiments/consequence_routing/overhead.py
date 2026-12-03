"""Direct exclusive wall-time accounting with the native search compiled in advance."""
import gzip
import itertools
import json
import subprocess
import time
from pathlib import Path
import numpy as np
from certify import compile_table,lower
from run import layout_graph

here=Path(__file__).parent
exe='/tmp/rrl-costed-route'
subprocess.run(['c++','-O3','-std=c++17',str(here/'astar.cpp'),'-o',exe],check=True)
data=json.load(gzip.open(here/'meeting.json.gz'))
tick=time.perf_counter
start=tick()
table=compile_table()
compile_seconds=tick()-start
rows=[]
for r in data:
    if r['width']<=6 or 'sabre' not in r:
        continue
    gates=r['interactions']
    for mode in [0,1]:
        start=tick()
        weights=lower(r['width'],gates,table)['active'] if mode else []
        fit=tick()-start
        denominator=weights[0][3] if weights else 1
        records=[(r['width'],len(gates),len(weights),r['h4']['cost'],denominator),*gates]
        for wires,base,weight,den in weights:
            pos,nxt=layout_graph(4)
            order=np.lexsort(tuple(pos[:,i] for i in reversed(range(4))))
            val=np.zeros(24,dtype=int)
            tails=[val[order]]
            for a,b in reversed(gates):
                if a in wires and b in wires:
                    adjacent=abs(pos[:,wires.index(a)]-pos[:,wires.index(b)])==1
                    val=np.where(adjacent,val,10000)
                    for _ in range(6):
                        val=np.minimum(val,val[nxt].min(1)+1)
                tails.append(val[order])
            assert tails[-1][0]==base
            records.extend([(*wires,weight),*reversed(tails)])
        inp='\n'.join(' '.join(map(str,item)) for item in records)+'\n'
        raw=subprocess.check_output([exe,str(mode),'1000000'],input=inp,text=True)
        seconds=tick()-start
        hdr=raw.splitlines()[0].split()
        ref=json.loads((here/('astar-'+r['name']+'.json')).read_text())
        expected=next(x for x in ref if x['mode']==mode)
        assert [int(v) for v in hdr[:4]]==[expected['lower'],expected['best'],1,expected['expanded']]
        rows.append(dict(name=r['name'],mode=mode,seconds=seconds,lp=fit,native_seconds=float(hdr[-1])))
(here/'overhead.json').write_text(json.dumps(dict(once_seconds=compile_seconds,rows=rows),indent=1)+'\n')
print(rows)
