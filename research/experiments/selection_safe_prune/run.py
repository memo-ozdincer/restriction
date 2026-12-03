from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import time

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'consequence_circuit'))
from portfolio import exact

src=here.parent/'selection_native/native.json.gz'
data=json.load(gzip.open(src))
bank=[r for r in data['records'] if r['method']=='raw']
subprocess.run(['c++','-O3','-std=c++17',str(here/'search.cpp'),'-o','/tmp/rrl-safe-prune'],check=True)
server=subprocess.Popen(['/tmp/rrl-safe-prune'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
ready=server.stdout.readline().strip().split()
assert ready[0]=='READY'
rows=defaultdict(list);time_results=[]
modes=[-1,0,1,3,2,-2]
for order in [modes,list(reversed(modes))]:
    for mode in order:
        tick=time.perf_counter();kernel=0
        for j,item in enumerate(bank):
            seq=item['path']
            server.stdin.write(' '.join(map(str,[mode,len(seq),*seq]))+'\n');server.stdin.flush()
            res=json.loads(server.stdout.readline())
            kernel+=res.pop('ns')
            if len(rows[mode])==j:
                exact(data['targets'][item['root']],res['seq'])
                res.update(root=item['root'],index=item['index'])
                if mode in (0,1,3):
                    ref=rows[-1][j]
                    assert res['edits']==ref['edits'] and res['seq']==ref['seq'] and res['passes']==ref['passes'],(mode,j)
                rows[mode].append(res)
        time_results.append(dict(mode=mode,native_seconds=kernel*1e-9,whole_seconds=time.perf_counter()-tick))
server.stdin.close();assert server.wait()==0
stats={}
for mode,items in rows.items():
    vals=defaultdict(list)
    for r in items:vals[r['root']].append(len(r['seq']))
    stats[mode]=dict(outputs=sum(map(len,vals.values())),portfolio=sum(map(min,vals.values())),
                     probes=sum(x['probes'] for x in items),passes=sum(x['passes'] for x in items),
                     kernel_seconds=[x['native_seconds'] for x in time_results if x['mode']==mode])
result=dict(source_hash=hashlib.sha256(src.read_bytes()).hexdigest(),init_seconds=float(ready[1]),timings=time_results,
            stats=stats,host=platform.platform(),compiler=subprocess.check_output(['c++','--version'],text=True).splitlines()[0])
(here/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
with gzip.open(here/'rows.json.gz','wt') as f:json.dump(rows,f,separators=(',',':'))
print(stats)
