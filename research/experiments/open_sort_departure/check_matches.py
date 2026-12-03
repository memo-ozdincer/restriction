"""Reconstruct and exhaust the two independently positive published-cost widens."""
import gzip,json,subprocess,tempfile,time
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent/'moonshot_council_20261203/optimization_pilot/verify_network.cpp'
catalog=json.loads((here/'frontiers.json').read_text())['pairs']
lookup={(p['core']['width']+1,p['core']['depth']):p['core']['network'] for p in catalog}
rows=json.load(gzip.open(here/'front_match.json.gz','rt'))
out=[]
with tempfile.TemporaryDirectory() as folder:
    tmp=Path(folder)
    code=src.read_text().replace('n>28','n>32').replace('uint64_t,28','uint64_t,32')
    (tmp/'verify.cpp').write_text(code)
    subprocess.run(['clang++','-std=c++17','-O3','-mcpu=native',str(tmp/'verify.cpp'),'-o',str(tmp/'verify')],check=True)
    for r in rows:
        if r['status']!='sorted':continue
        n,d,rank=r['n'],r['depth'],r['rank']
        net=[[(i+(i>=rank),j+(j>=rank)) for i,j in l] for l in lookup[n,d]]
        for t,e in r['trace'][-1]['added']:net[t].append(e)
        text=f'{n} {d}\n'+'\n'.join(str(len(l))+' '+' '.join(f'{a} {b}' for a,b in l) for l in net)+'\n'
        (tmp/'network.in').write_text(text)
        t=time.monotonic()
        subprocess.run([str(tmp/'verify'),str(tmp/'network.in'),'1'],check=True)
        out.append(dict(width=n,depth=d,rank=rank,gates=sum(map(len,net)),rows=2**n,seconds=time.monotonic()-t,network=net))
        print(n,out[-1]['seconds'],flush=True)
(here/'matches.json').write_text(json.dumps(out)+'\n')
