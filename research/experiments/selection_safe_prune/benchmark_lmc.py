import gzip,json,subprocess,sys,time
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'consequence_circuit'))
from portfolio import exact
data=json.load(gzip.open(here.parent/'selection_native/native.json.gz'))
drafts=[r for r in data['records'] if r['method']=='optimized']
reference=json.load(gzip.open(here/'eight.json.gz'))['results']['3']['rows']
subprocess.run(['c++','-std=c++17','-O3',str(here/'six.cpp'),'-o','/tmp/rrl-lmc6'],check=True)
p=subprocess.Popen(['/tmp/rrl-lmc6'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
setup=p.stdout.readline()
results=[]
for order in [[4,5,6,7,8],[8,7,6,5,4]]:
    for mode in order:
        rows=[];start=time.perf_counter()
        for r,ref in zip(drafts,reference,strict=True):
            path=r['path'];p.stdin.write(' '.join(map(str,[mode,len(path),*path]))+'\n');p.stdin.flush()
            edits,calls,probes,excluded,kernel,nodes,lmc,*gates=p.stdout.readline().split()
            seq=list(map(int,gates))
            assert (r['root'],r['index'],seq)==(ref['root'],ref['j'],ref['seq'])
            exact(data['targets'][r['root']],seq)
            rows.append(dict(root=r['root'],index=r['index'],lookups=int(probes),kernel=float(kernel),nodes=int(nodes),lmc=int(lmc)))
        wall=time.perf_counter()-start
        totals={k:sum(r[k] for r in rows) for k in ('lookups','kernel','nodes','lmc')}
        print(mode,wall,totals,flush=True)
        results.append(dict(mode=mode,wall=wall,totals=totals,rows=rows))
p.stdin.close();assert p.wait()==0
with gzip.open(here/'benchmark_lmc.json.gz','wt') as f:json.dump(dict(setup=setup,results=results),f,separators=(',',':'))
