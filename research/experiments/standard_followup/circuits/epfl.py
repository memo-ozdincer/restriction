"""Exhaustive short ABC sequences, replaying every path from the unmodified root."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
ACTIONS = ['balance', 'rewrite', 'rewrite -z', 'refactor', 'refactor -z']
STANDARD = (0, 1, 3, 0, 1, 2, 0, 4, 2, 0)
NAMES = ['ctrl', 'int2float', 'router', 'cavlc', 'priority', 'adder', 'bar', 'sin']
STATS = re.compile(r'and =\s*(\d+)\s+lev =\s*(\d+)')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def evaluate(name, abc, benchmarks):
    start = time.monotonic()
    root, = benchmarks.glob(f'*/{name}.aig')
    paths = [()] + [seq for k in range(1, 4) for seq in itertools.product(range(5), repeat=k)]
    def route(seq):
        return [f'read_aiger "{root}"', 'strash'] + [ACTIONS[i] for i in seq]
    def execute(commands):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.abc') as script:
            script.write('\n'.join(commands) + '\n')
            script.flush()
            p = subprocess.run([abc, '-s', '-f', script.name], text=True, capture_output=True, check=True, cwd=Path(script.name).parent)
            output = p.stdout + p.stderr
            if 'Error:' in output or 'failed' in output.lower():
                raise RuntimeError(output[-4096:])
            return output
    seqs = paths + [STANDARD]
    run = execute([line for seq in seqs for line in route(seq) + ['print_stats']])
    stats = [tuple(map(int, m.groups())) for m in STATS.finditer(run)]
    assert len(stats) == len(seqs), (name, len(stats), run[-500:])
    stat = dict(zip(seqs, stats))
    def best(routes):
        return min(routes, key=lambda r: (stat[r][0],len(r),stat[r][1],r))
    bestpath = best(paths)
    monotone = best([s for s in paths if all(stat[s[:i]][0] <= stat[s[:i-1]][0] for i in range(1,len(s)+1))])
    strict = best([s for s in paths if all(stat[s[:i]][0] < stat[s[:i-1]][0] for i in range(1,len(s)+1))])
    greedy = ()
    for _ in range(3):
        greedy = min((greedy+(a,) for a in range(5)),key=lambda s:(stat[s][0],stat[s][1],s))
    pairs = []
    for k in (1,2):
        for p, q in itertools.combinations(itertools.product(range(5),repeat=k),2):
            if stat[p] == stat[q]:
                for a in range(5):
                    u,v = stat[p+(a,)][0],stat[q+(a,)][0]
                    if u != v:
                        pairs.append((abs(u-v),p,q,a,u,v))
    case = max(pairs, default=None)
    verify = {bestpath,monotone,strict,greedy,STANDARD}
    if case:
        _,p,q,a,*_ = case
        verify.update([p,q,p+(a,),q+(a,)])
    verified=[]
    with tempfile.TemporaryDirectory() as tmp:
        for seq in sorted(verify):
            cand = Path(tmp)/'test.aig'
            out = execute(route(seq)+[f'write_aiger -s "{cand}"',f'cec "{root}" "{cand}"'])
            assert 'equivalent' in out and 'NOT EQUIVALENT' not in out.upper(), out
            verified.append(dict(path=seq,file_sha=sha(cand),cec=out.splitlines()[-1]))
    packed=lambda s:dict(seq=s,trajectory=[stat[s[:i]] for i in range(len(s)+1) if s[:i] in stat])
    return dict(name=name,source_sha=sha(root),root=stat[()],best=packed(bestpath),monotone=packed(monotone),strict=packed(strict),greedy=packed(greedy),resyn2=stat[STANDARD],aliased_cases=len(pairs),alias=case,verified=verified,states=[dict(seq=s,stat=stat[s]) for s in paths],wall_s=time.monotonic()-start)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('tool_dir',type=Path)
    p.add_argument('--workers',type=int,default=4)
    args=p.parse_args()
    base=args.tool_dir.resolve()
    abc=base/'abc'/'abc'
    bench=base/'epfl-benchmarks'
    with ThreadPoolExecutor(args.workers) as pool:
        results=list(pool.map(lambda name:evaluate(name,abc,bench),NAMES))
    (HERE/'epfl.json').write_text(json.dumps(dict(actions=ACTIONS,abc_sha=sha(abc),results=results),indent=1)+'\n')
    for r in results:
        print(r['name'],r['root'],r['best'],r['strict']['trajectory'][-1],r['monotone']['trajectory'][-1],r['greedy']['trajectory'][-1],r['resyn2'],r['alias'],flush=True)
if __name__=='__main__':
    main()
