"""Build a temporary derivative of the frozen kernel; keep the baseline source intact."""
import gzip
import hashlib
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

here = Path(__file__).resolve().parent
prior = here.parent / 'selection_safe_prune'
sys.path.insert(0, str(here.parent/'consequence_circuit'))
from portfolio import exact

def load(path):
    with gzip.open(path) as f:
        return json.load(f)

data = load(here.parent/'selection_native/native.json.gz')
records = [r for r in data['records'] if r['method']=='optimized']
refs = load(prior/'eight.json.gz')['results']['3']['rows']
src = (prior/'six.cpp').read_text()
anchor = ' if(mode<4)return bound<6>(m,mode==3)>budget;'
assert src.count(anchor)==1
# Recursive call delegates to the unmodified mode-8 pruning path and cache.
src = src.replace('#include "lmc.hpp"', '#include "lmc.hpp"\n#include "host.hpp"')
src = src.replace(anchor, ''' if(mode==9){
   if(prune_budget(m,budget,8,st))return true;
   auto eligible=[&](Map x){
     if(directional_bound<6>(x,false)+1!=budget)return false;
     return host_direction<6>(x)>budget;
   };
   return eligible(m) || eligible(transpose_map<6>(m));
 }
''' + anchor)
with tempfile.TemporaryDirectory() as folder:
    path=Path(folder)
    (path/'kernel.cpp').write_text(src)
    subprocess.run(['c++','-std=c++17','-O3','-I',str(here),'-I',str(prior),
                    str(path/'kernel.cpp'),'-o',str(path/'kernel')],check=True)
    p=subprocess.Popen([str(path/'kernel')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    setup=p.stdout.readline().strip()
    for mode in [8,9,9,8]:
        total_nodes=0
        kernel=0.
        seqs=[]
        start=time.perf_counter()
        for r,ref in zip(records,refs,strict=True):
            gates=r['path']
            p.stdin.write(' '.join(map(str,[mode,len(gates),*gates]))+'\n');p.stdin.flush()
            _,_,_,_,seconds,nodes,_,*out=p.stdout.readline().split()
            seq=list(map(int,out))
            assert (r['root'],r['index'],seq)==(ref['root'],ref['j'],ref['seq'])
            seqs.append(seq)
            kernel+=float(seconds)
            total_nodes+=int(nodes)
        elapsed=time.perf_counter()-start
        for row,seq in zip(records,seqs):
            exact(data['targets'][row['root']],seq)
        print(json.dumps(dict(mode=mode,verified=len(seqs),wall=elapsed,kernel=kernel,nodes=total_nodes,
                              digest=hashlib.sha256(json.dumps(seqs).encode()).hexdigest(),setup=setup)),flush=True)
    p.stdin.close()
    assert p.wait()==0
