import gzip
import json
from pathlib import Path
import subprocess
import sys
import time
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'consequence_circuit'))
from portfolio import exact
data=json.load(gzip.open(here.parent/'selection_native/native.json.gz'))
rows=[r for r in data['records'] if r['method']=='optimized']
subprocess.run(['c++','-O3','-std=c++17',str(here/'six.cpp'),'-o','/tmp/rrl-safe-six'],check=True)
p=subprocess.Popen(['/tmp/rrl-safe-six'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
ready=p.stdout.readline().split()
res={}
if '--after-reverse' in sys.argv:
    rows=[dict(root=r['root'],index=r['index'],path=r['seq']) for r in json.load(gzip.open(here/'reverse_repeat.json.gz'))]
modes=[3,2] if '--deep' in sys.argv else [1,0]
if '--swap' in sys.argv:modes=modes[::-1]
if '--after-reverse' in sys.argv:modes=[3]
for mode in modes:
    a=[];start=time.perf_counter()
    for i,r in enumerate(rows):
        path=r['path']
        p.stdin.write(' '.join(map(str,[mode,len(path),*path]))+'\n');p.stdin.flush()
        edits,calls,lookups,excluded,t,*gates=p.stdout.readline().split()
        seq=list(map(int,gates))
        exact(data['targets'][r['root']],seq)
        if len(modes)>1 and mode==modes[1]:assert seq==res[modes[0]]['rows'][i]['seq']
        a.append(dict(root=r['root'],j=r['index'],before=len(path),seq=seq,calls=int(calls),
                      lookups=int(lookups),excluded=int(excluded),edits=int(edits),seconds=float(t)))
    res[mode]=dict(rows=a,wall=time.perf_counter()-start)
    costs=sum(min(len(x['seq']) for x in a if x['root']==i) for i in range(100))
    print(mode,costs,sum(x['before']-len(x['seq']) for x in a),sum(x['lookups'] for x in a),res[mode]['wall'],flush=True)
p.stdin.close();assert p.wait()==0
with gzip.open(here/('combined.json.gz' if '--after-reverse' in sys.argv else 'timing_reversed.json.gz' if '--swap' in sys.argv else 'eight.json.gz' if '--deep' in sys.argv else 'six.json.gz'),'wt') as dst:json.dump(dict(ball=int(ready[1]),setup=float(ready[2]),results=res),dst,separators=(',',':'))
