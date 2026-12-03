"""Build a minimally changed fork of the original C++ trainer and run the paired arms."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
import gzip
import math
import subprocess
import tempfile

root=Path(__file__).resolve().parent
original=root.parent/'departure_censored'
source=(original/'train.cpp').read_text()
def patch(s,old,new):
    assert s.count(old)==1
    return s.replace(old,new)

source=patch(source,'int goal=std::stoi(argv[1]),','int goal=40, prior=std::stoi(argv[1]),')
source=patch(source,'std::string stem="train-"+std::to_string(goal)','for(double &v:logits) if (!(std::cin >> v)) return 2;\n    std::string stem="recover-"+std::to_string(prior)')
source=patch(source,'choose(67000+seed), tie(97000+seed)','choose(371000+seed), tie(549000+seed)')
def fork(pair):
    prior,seed=pair
    stem=f'recover-{prior}-{seed}'
    if prior:
        with gzip.open(original/f'train-{prior}-{seed}.txt.gz','rt') as f:
            t,*p=list(f)[-1].split()
        assert t=='65536' and len(p)==440
        init=[math.log(float(x)) for x in p]
    else:
        init=[0.]*440
    subprocess.run([exe,str(prior),str(seed)],input=' '.join(map(str,init)),text=True,check=True,cwd=root)
    for ext in ('.dat','.txt'):
        path=root/(stem+ext)
        (root/(stem+ext+'.gz')).write_bytes(gzip.compress(path.read_bytes(),mtime=0))
        path.unlink()
with tempfile.TemporaryDirectory() as temp:
    cpp=Path(temp)/'recover.cpp'
    cpp.write_text(source)
    exe=Path(temp)/'recover'
    subprocess.run(['clang++','-std=c++17','-O3','-mcpu=native',cpp,'-o',exe],check=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(fork,product([36,0,33,40],range(4))))
