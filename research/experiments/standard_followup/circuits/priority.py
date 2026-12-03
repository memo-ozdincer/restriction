"""Replay every depth-three prefix, common optimizer, technology mapping and SAT."""
from concurrent.futures import ThreadPoolExecutor
import itertools
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from epfl import ACTIONS,HERE,STATS,sha

def main():
    tools=Path(sys.argv[1]).resolve()
    abc=tools/'abc'/'abc'
    rc=tools/'abc'/'abc.rc'
    root=tools/'epfl-benchmarks'/'random_control'/'priority.aig'
    published=tools/'epfl-benchmarks'/'best_results'/'size'/'priority_size_2026.blif'
    lut=re.compile(r'\bnd =\s*(\d+).*?lev =\s*(\d+)')
    def run(seq):
        with tempfile.TemporaryDirectory() as d:
            tmp=Path(d)
            cmd=[f'source "{rc}"',f'read_aiger "{root}"','strash']
            cmd.extend(ACTIONS[i] for i in seq)
            cmd+=['print_stats','compress2rs','print_stats','if -K 6 -a','print_stats','write_blif final.blif',f'cec "{root}" final.blif']
            p=subprocess.run([abc,'-s','-c','; '.join(cmd)],cwd=tmp,check=True,capture_output=True,text=True)
            out=p.stdout+p.stderr
            assert 'Networks are equivalent' in out and 'NOT EQUIVALENT' not in out.upper(),out[-1000:]
            stat=[list(map(int,x.groups())) for x in STATS.finditer(out)]
            mapped=[list(map(int,x.groups())) for x in lut.finditer(out)]
            assert len(stat)==2 and len(mapped)==1,out
            return dict(prefix=seq,unmapped=stat[0],compressed=stat[1],mapped=mapped[0],sha=sha(tmp/'final.blif'),cec=True)
    with tempfile.TemporaryDirectory() as d:
        p=subprocess.run([abc,'-s','-c',f'read_blif "{published}"; print_stats; cec -n "{root}" "{published}"'],cwd=d,check=True,capture_output=True,text=True)
        assert 'Networks are equivalent' in p.stdout,p.stdout
        record=list(map(int,lut.search(p.stdout).groups()))
    with ThreadPoolExecutor(4) as pool:
        rows=list(pool.map(run,[()]+list(itertools.product(range(5),repeat=3))))
    (HERE/'priority.json').write_text(json.dumps(dict(published=record,published_sha=sha(published),rows=rows),indent=1)+'\n')
    for k in ('unmapped','compressed','mapped'):
        print(k,min(rows,key=lambda x:x[k]),flush=True)
    print('empty',rows[0])
    print('published',record)
if __name__=='__main__':
    main()
